# Ultra-Restrictive IAM Policy Analysis

## Overview

This document details the **most restrictive possible IAM policy** for the EC2 provisioner script, implementing defense-in-depth security principles.

## Security Enhancements Over Standard Restrictive Policy

### 🔒 Additional Restrictions Added

| Security Control | Implementation | Benefit |
|-----------------|----------------|---------|
| **Time-Based Access** | Policy expires 2026-12-31 | Prevents long-term credential abuse |
| **EBS Optimization Block** | `ec2:EbsOptimized: false` | Prevents premium instance features |
| **Placement Group Block** | `ec2:PlacementGroup: null` | Prevents cluster networking |
| **Port Restriction** | Only TCP port 22 allowed | Prevents other service exposure |
| **Protocol Lock** | Only TCP protocol | Prevents UDP/ICMP rules |
| **AMI Virtualization** | Only HVM virtualization | Modern security standards |
| **Root Device Type** | Only EBS root devices | Prevents instance store |
| **Explicit Denies** | Blocks dangerous actions | Defense against privilege escalation |
| **IAM Protection** | Denies all IAM operations | Prevents permission changes |

### 🛡️ Defense-in-Depth Layers

#### Layer 1: Resource Restrictions
- **Account ID Lock**: `169753354726` (your account only)
- **Region Lock**: `us-east-1` only
- **Resource Type Lock**: Specific ARN patterns only

#### Layer 2: Conditional Controls
- **Instance Type**: Exactly `t2.micro`
- **Volume Size**: Maximum 10GB
- **Volume Type**: Exactly `gp2`
- **Time Window**: 2024-2026 only

#### Layer 3: Explicit Denies
- **Dangerous EC2 Actions**: Volume modifications, instance changes
- **IAM Operations**: All IAM actions blocked
- **Privilege Escalation**: Role assumption blocked

#### Layer 4: Tag Controls
- **Tag Keys**: Only `Name` and `Service` allowed
- **Tag Values**: Must match expected patterns
- **Tag Context**: Only during instance creation

## Policy Comparison

```json
// ULTRA-RESTRICTIVE ADDITIONS:

// Time-based expiration
"DateLessThan": {
  "aws:CurrentTime": "2026-12-31T23:59:59Z"
}

// Exact volume type (not just "like")
"StringEquals": {
  "ec2:VolumeType": "gp2"  // Was StringLike
}

// Prevent premium features
"Bool": {
  "ec2:EbsOptimized": "false"
},
"Null": {
  "ec2:PlacementGroup": "true"
}

// Port and protocol restrictions
"ForAllValues:NumericBetween": {
  "ec2:FromPort": ["22", "22"],
  "ec2:ToPort": ["22", "22"]
},
"ForAllValues:StringEquals": {
  "ec2:Protocol": ["tcp"]
}

// Explicit deny statements
{
  "Effect": "Deny",
  "Action": [
    "ec2:ModifyInstanceAttribute",
    "iam:*",
    "sts:AssumeRole*"
  ]
}
```

## Security Benefits

### ✅ Prevents Cost Overruns
- **Instance Type Lock**: Cannot create expensive instances
- **Volume Size Cap**: Maximum 10GB storage
- **Feature Restrictions**: No premium EC2 features

### ✅ Prevents Privilege Escalation
- **IAM Denial**: Cannot modify permissions
- **Role Denial**: Cannot assume other roles
- **Instance Profile Denial**: Cannot attach IAM roles to instances

### ✅ Prevents Resource Abuse
- **Time Expiration**: Policy automatically expires
- **Region Lock**: Cannot operate outside us-east-1
- **Protocol Restrictions**: Only SSH access allowed

### ✅ Prevents Configuration Drift
- **Exact Specifications**: No flexibility for different configurations
- **Tag Enforcement**: Only specific tags allowed
- **AMI Restrictions**: Only Amazon-owned, HVM, EBS-root AMIs

## Risk Assessment

| Risk Category | Mitigation | Residual Risk |
|---------------|------------|---------------|
| **Cost Overrun** | ✅ Eliminated | None - locked to t2.micro + 10GB |
| **Privilege Escalation** | ✅ Eliminated | None - all IAM actions denied |
| **Resource Abuse** | ✅ Minimized | Low - time-limited access |
| **Network Exposure** | ✅ Controlled | Low - SSH only, controlled SG |
| **Data Exfiltration** | ✅ Limited | Medium - instance has internet access |

## Implementation

### Apply Ultra-Restrictive Policy
```bash
# Create the policy
aws iam create-policy \
  --policy-name EC2ProvisionerUltraRestrictive \
  --policy-document file://iam-policy-ultra-restrictive.json

# Attach to your user
aws iam attach-user-policy \
  --user-name deployer \
  --policy-arn arn:aws:iam::169753354726:policy/EC2ProvisionerUltraRestrictive
```

### Validation Commands
```bash
# Test policy simulation
aws iam simulate-principal-policy \
  --policy-source-arn arn:aws:iam::169753354726:user/deployer \
  --action-names ec2:RunInstances \
  --resource-arns arn:aws:ec2:us-east-1:169753354726:instance/*

# Test with wrong instance type (should fail)
aws iam simulate-principal-policy \
  --policy-source-arn arn:aws:iam::169753354726:user/deployer \
  --action-names ec2:RunInstances \
  --resource-arns arn:aws:ec2:us-east-1:169753354726:instance/* \
  --context-entries ContextKeyName=ec2:InstanceType,ContextKeyValues=t3.micro,ContextKeyType=string
```

## Monitoring and Compliance

### CloudTrail Monitoring
Monitor these events for policy violations:
- `RunInstances` with wrong parameters
- `CreateSecurityGroup` outside allowed patterns
- Any `Deny` events in CloudTrail logs

### Compliance Checks
- ✅ Instance type is always t2.micro
- ✅ Volume size never exceeds 10GB
- ✅ Security groups only allow port 22/TCP
- ✅ Only Name and Service tags applied
- ✅ No IAM operations attempted

## Emergency Procedures

### Policy Too Restrictive?
If the policy blocks legitimate operations:

1. **Identify the specific denial** in CloudTrail
2. **Verify it's actually needed** for the script
3. **Create a new policy version** with minimal additional permissions
4. **Test thoroughly** before applying

### Policy Expiration
The policy expires 2026-12-31. Before expiration:

1. **Review usage patterns** from CloudTrail
2. **Update expiration date** if still needed
3. **Consider tighter restrictions** based on actual usage

## Conclusion

This ultra-restrictive policy implements **maximum security** while maintaining functionality. It follows the principle of **explicit deny over implicit allow** and provides **defense-in-depth** protection against:

- Cost overruns
- Privilege escalation  
- Resource abuse
- Configuration drift
- Time-based attacks

**Recommendation**: Use this policy for production environments where security is paramount.