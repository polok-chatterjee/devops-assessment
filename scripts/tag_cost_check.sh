#!/usr/bin/env bash
# Lists AWS resources missing the Owner tag (FinOps guardrail). Requires AWS CLI + credentials.
aws resourcegroupstaggingapi get-resources --query "ResourceTagMappingList[?!(Tags[?Key=='Owner'])].ResourceARN" --output text
