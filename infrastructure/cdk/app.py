#!/usr/bin/env python3
import os

import aws_cdk as cdk

from infrastructure.cdk.stack import NorthwindApiStack


app = cdk.App()

NorthwindApiStack(
    app,
    app.node.try_get_context("stack_name") or os.getenv("CDK_STACK_NAME", "NorthwindApiStack"),
    env=cdk.Environment(
        account=os.getenv("CDK_DEFAULT_ACCOUNT"),
        region=os.getenv("AWS_REGION", "us-east-1"),
    ),
)

app.synth()
