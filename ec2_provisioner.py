#!/usr/bin/env python3
"""
EC2 Instance Provisioner

A Python script that automates the creation of AWS EC2 instances with:
- t2.micro instance type
- Custom security group with SSH access
- 10GB EBS volume
- Proper tagging (Service: test)
"""

import boto3
import sys
import time
import logging
from botocore.exceptions import ClientError, NoCredentialsError, PartialCredentialsError

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class EC2Provisioner:
    """Main class for EC2 instance provisioning operations."""
    
    def __init__(self, region='us-east-1'):
        """Initialize the EC2 provisioner with AWS client."""
        self.region = region
        self.ec2_client = None
        self.ec2_resource = None
        
    def initialize_aws_clients(self):
        """Initialize AWS EC2 client and resource with credential validation."""
        try:
            logger.info(f"Initializing AWS clients for region: {self.region}")
            self.ec2_client = boto3.client('ec2', region_name=self.region)
            self.ec2_resource = boto3.resource('ec2', region_name=self.region)
            
            # Test credentials by making a simple API call
            self.ec2_client.describe_regions(RegionNames=[self.region])
            logger.info("AWS credentials validated successfully")
            return True
            
        except NoCredentialsError:
            logger.error("AWS credentials not found. Please configure your credentials.")
            return False
        except PartialCredentialsError:
            logger.error("Incomplete AWS credentials. Please check your configuration.")
            return False
        except ClientError as e:
            logger.error(f"AWS client initialization failed: {e}")
            return False
            
    def get_default_vpc(self):
        """Get the default VPC for the region."""
        try:
            logger.info("Looking for default VPC")
            response = self.ec2_client.describe_vpcs(
                Filters=[{'Name': 'isDefault', 'Values': ['true']}]
            )
            
            if not response['Vpcs']:
                logger.error("No default VPC found in this region")
                return None
                
            vpc_id = response['Vpcs'][0]['VpcId']
            logger.info(f"Found default VPC: {vpc_id}")
            return vpc_id
            
        except ClientError as e:
            logger.error(f"Failed to get default VPC: {e}")
            return None
            
    def get_latest_amazon_linux_ami(self):
        """Get the latest Amazon Linux 2 AMI ID."""
        try:
            logger.info("Looking for latest Amazon Linux 2 AMI")
            response = self.ec2_client.describe_images(
                Owners=['amazon'],
                Filters=[
                    {'Name': 'name', 'Values': ['amzn2-ami-hvm-*']},
                    {'Name': 'architecture', 'Values': ['x86_64']},
                    {'Name': 'virtualization-type', 'Values': ['hvm']},
                    {'Name': 'state', 'Values': ['available']}
                ]
            )
            
            if not response['Images']:
                logger.error("No Amazon Linux 2 AMI found")
                return None
                
            # Sort by creation date and get the latest
            images = sorted(response['Images'], key=lambda x: x['CreationDate'], reverse=True)
            ami_id = images[0]['ImageId']
            logger.info(f"Found latest Amazon Linux 2 AMI: {ami_id}")
            return ami_id
            
        except ClientError as e:
            logger.error(f"Failed to get Amazon Linux AMI: {e}")
            return None
            
    def create_security_group(self, vpc_id, group_name="test-instance-sg"):
        """Create a security group with SSH access."""
        try:
            logger.info(f"Creating security group: {group_name}")
            
            # Create security group
            response = self.ec2_client.create_security_group(
                GroupName=group_name,
                Description='Security group for test EC2 instance with SSH access',
                VpcId=vpc_id
            )
            
            security_group_id = response['GroupId']
            logger.info(f"Created security group: {security_group_id}")
            
            # Add SSH ingress rule
            self.ec2_client.authorize_security_group_ingress(
                GroupId=security_group_id,
                IpPermissions=[
                    {
                        'IpProtocol': 'tcp',
                        'FromPort': 22,
                        'ToPort': 22,
                        'IpRanges': [{'CidrIp': '0.0.0.0/0', 'Description': 'SSH access from anywhere'}]
                    }
                ]
            )
            logger.info("Added SSH ingress rule to security group")
            
            return security_group_id
            
        except ClientError as e:
            if e.response['Error']['Code'] == 'InvalidGroup.Duplicate':
                logger.warning(f"Security group {group_name} already exists")
                # Get existing security group ID
                response = self.ec2_client.describe_security_groups(
                    Filters=[
                        {'Name': 'group-name', 'Values': [group_name]},
                        {'Name': 'vpc-id', 'Values': [vpc_id]}
                    ]
                )
                if response['SecurityGroups']:
                    return response['SecurityGroups'][0]['GroupId']
            logger.error(f"Failed to create security group: {e}")
            return None
            
    def create_ec2_instance(self, ami_id, security_group_id, instance_name="Test-Instance"):
        """Create EC2 instance with specified configuration."""
        try:
            logger.info("Creating EC2 instance")
            
            # Instance configuration
            instance_config = {
                'ImageId': ami_id,
                'InstanceType': 't2.micro',
                'SecurityGroupIds': [security_group_id],
                'MinCount': 1,
                'MaxCount': 1,
                'BlockDeviceMappings': [
                    {
                        'DeviceName': '/dev/xvda',
                        'Ebs': {
                            'VolumeSize': 10,
                            'VolumeType': 'gp2',
                            'DeleteOnTermination': True
                        }
                    }
                ],
                'TagSpecifications': [
                    {
                        'ResourceType': 'instance',
                        'Tags': [
                            {'Key': 'Name', 'Value': instance_name},
                            {'Key': 'Service', 'Value': 'test'}
                        ]
                    }
                ]
            }
            
            response = self.ec2_client.run_instances(**instance_config)
            instance_id = response['Instances'][0]['InstanceId']
            logger.info(f"Created EC2 instance: {instance_id}")
            
            return instance_id
            
        except ClientError as e:
            logger.error(f"Failed to create EC2 instance: {e}")
            return None
            
    def wait_for_instance_running(self, instance_id, timeout=300):
        """Wait for instance to reach running state."""
        try:
            logger.info(f"Waiting for instance {instance_id} to reach running state")
            
            waiter = self.ec2_client.get_waiter('instance_running')
            waiter.wait(
                InstanceIds=[instance_id],
                WaiterConfig={'Delay': 15, 'MaxAttempts': timeout // 15}
            )
            
            logger.info(f"Instance {instance_id} is now running")
            return True
            
        except Exception as e:
            logger.error(f"Failed to wait for instance running state: {e}")
            return False
            
    def get_instance_public_ip(self, instance_id):
        """Get the public IP address of an instance."""
        try:
            response = self.ec2_client.describe_instances(InstanceIds=[instance_id])
            
            if response['Reservations']:
                instance = response['Reservations'][0]['Instances'][0]
                public_ip = instance.get('PublicIpAddress')
                if public_ip:
                    logger.info(f"Instance public IP: {public_ip}")
                    return public_ip
                else:
                    logger.warning("Instance does not have a public IP address")
                    return None
                    
        except ClientError as e:
            logger.error(f"Failed to get instance public IP: {e}")
            return None
            
    def provision_ec2_instance(self):
        """Main orchestration function to provision complete EC2 setup."""
        logger.info("Starting EC2 instance provisioning")
        
        # Initialize AWS clients
        if not self.initialize_aws_clients():
            return None
            
        # Get default VPC
        vpc_id = self.get_default_vpc()
        if not vpc_id:
            return None
            
        # Get latest Amazon Linux AMI
        ami_id = self.get_latest_amazon_linux_ami()
        if not ami_id:
            return None
            
        # Create security group
        security_group_id = self.create_security_group(vpc_id)
        if not security_group_id:
            return None
            
        # Create EC2 instance
        instance_id = self.create_ec2_instance(ami_id, security_group_id)
        if not instance_id:
            return None
            
        # Wait for instance to be running
        if not self.wait_for_instance_running(instance_id):
            return None
            
        # Get public IP
        public_ip = self.get_instance_public_ip(instance_id)
        
        # Return results
        results = {
            'instance_id': instance_id,
            'security_group_id': security_group_id,
            'public_ip': public_ip,
            'vpc_id': vpc_id,
            'ami_id': ami_id
        }
        
        logger.info("EC2 instance provisioning completed successfully")
        return results


def main():
    """Main function for command-line execution."""
    print("🚀 EC2 Instance Provisioner")
    print("=" * 50)
    
    # Create provisioner
    provisioner = EC2Provisioner()
    
    # Provision instance
    results = provisioner.provision_ec2_instance()
    
    if results:
        print("\n✅ Instance provisioned successfully!")
        print(f"📋 Instance ID: {results['instance_id']}")
        print(f"🔒 Security Group ID: {results['security_group_id']}")
        print(f"🌐 Public IP: {results['public_ip'] or 'Not assigned'}")
        print(f"🏠 VPC ID: {results['vpc_id']}")
        print(f"💿 AMI ID: {results['ami_id']}")
        
        if results['public_ip']:
            print(f"\n🔑 SSH Command:")
            print(f"ssh -i your-key.pem ec2-user@{results['public_ip']}")
        
        return 0
    else:
        print("\n❌ Instance provisioning failed!")
        print("Check the logs above for details.")
        return 1


if __name__ == "__main__":
    sys.exit(main())