import os

from aws_cdk import Duration, Stack
from aws_cdk import aws_cloudwatch as cloudwatch
from aws_cdk import aws_cloudwatch_actions as cloudwatch_actions
from aws_cdk import aws_ec2 as ec2
from aws_cdk import aws_ecs as ecs
from aws_cdk import aws_ecs_patterns as ecs_patterns
from aws_cdk import aws_logs as logs
from aws_cdk import aws_secretsmanager as secretsmanager
from constructs import Construct


class NorthwindApiStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        vpc = ec2.Vpc(self, "NorthwindVpc", max_azs=2)
        cluster = ecs.Cluster(self, "NorthwindCluster", vpc=vpc)

        log_group = logs.LogGroup(
            self,
            "NorthwindLogGroup",
            log_group_name="/aws/northwind/api",
            retention=logs.RetentionDays.ONE_MONTH,
        )

        task_def = ecs.FargateTaskDefinition(
            self,
            "NorthwindTaskDef",
            cpu=512,
            memory_limit_mib=1024,
        )

        image_uri = os.getenv("ECR_REPOSITORY_URI", "public.ecr.aws/docker/library/python:3.12-slim")
        secrets: dict[str, ecs.Secret] = {}

        db_secret_arn = os.getenv("DB_SECRET_ARN")
        if db_secret_arn:
            secret = secretsmanager.Secret.from_secret_complete_arn(self, "DbSecret", db_secret_arn)
            secrets = {
                "DATABASE_URL": ecs.Secret.from_secrets_manager(secret, field="DATABASE_URL"),
                "JWT_SECRET_KEY": ecs.Secret.from_secrets_manager(secret, field="JWT_SECRET_KEY"),
            }

        container = task_def.add_container(
            "NorthwindContainer",
            image=ecs.ContainerImage.from_registry(image_uri),
            logging=ecs.LogDriver.aws_logs(stream_prefix="northwind", log_group=log_group),
            environment={
                "PROJECT_NAME": "Northwind API",
                "ENVIRONMENT": "prod",
                "LOG_LEVEL": "INFO",
            },
            secrets=secrets,
        )

        container.add_port_mappings(ecs.PortMapping(container_port=8000))

        service = ecs_patterns.ApplicationLoadBalancedFargateService(
            self,
            "NorthwindService",
            cluster=cluster,
            task_definition=task_def,
            public_load_balancer=True,
            desired_count=2,
        )

        service.target_group.configure_health_check(path="/health", healthy_threshold_count=2, interval=Duration.seconds(30))

        scalable_target = service.service.auto_scale_task_count(min_capacity=2, max_capacity=6)
        scalable_target.scale_on_cpu_utilization("CpuScaling", target_utilization_percent=60)

        error_alarm = cloudwatch.Alarm(
            self,
            "Northwind5xxAlarm",
            metric=service.target_group.metric_http_code_target(
                http_code="5XX", statistic="Sum", period=Duration.minutes(5)
            ),
            evaluation_periods=1,
            threshold=5,
            comparison_operator=cloudwatch.ComparisonOperator.GREATER_THAN_THRESHOLD,
        )

        cpu_alarm = cloudwatch.Alarm(
            self,
            "NorthwindCpuAlarm",
            metric=service.service.metric_cpu_utilization(period=Duration.minutes(5)),
            evaluation_periods=1,
            threshold=80,
            comparison_operator=cloudwatch.ComparisonOperator.GREATER_THAN_THRESHOLD,
        )

        ops_topic = self._get_ops_topic()
        error_alarm.add_alarm_action(cloudwatch_actions.SnsAction(ops_topic))
        cpu_alarm.add_alarm_action(cloudwatch_actions.SnsAction(ops_topic))

    def _get_ops_topic(self):
        from aws_cdk import aws_sns as sns
        from aws_cdk import aws_sns_subscriptions as subs

        topic = sns.Topic(self, "NorthwindAlerts", display_name="Northwind API Alerts")
        ops_email = os.getenv("OPS_ALERT_EMAIL")
        if ops_email:
            topic.add_subscription(subs.EmailSubscription(ops_email))
        return topic
