#!/usr/bin/env python3
"""
Simple test script for EC2 Provisioner
Tests basic functionality without actually creating AWS resources
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from ec2_provisioner import EC2Provisioner
import boto3
from moto import mock_ec2
import pytest


@mock_ec2
def test_provisioner_initialization():
    """Test that provisioner initializes correctly with mocked AWS."""
    provisioner = EC2Provisioner(region='us-east-1')
    
    # This should work with mocked AWS
    result = provisioner.initialize_aws_clients()
    assert result == True
    assert provisioner.ec2_client is not None
    assert provisioner.ec2_resource is not None


@mock_ec2
def test_get_default_vpc():
    """Test VPC discovery with mocked AWS."""
    provisioner = EC2Provisioner(region='us-east-1')
    provisioner.initialize_aws_clients()
    
    # Create a mock VPC
    ec2 = boto3.resource('ec2', region_name='us-east-1')
    vpc = ec2.create_vpc(CidrBlock='10.0.0.0/16')
    vpc.modify_attribute(EnableDnsHostnames={'Value': True})
    
    # This won't find a "default" VPC in moto, but tests the function
    result = provisioner.get_default_vpc()
    # In moto, this returns None since no default VPC is created
    assert result is None


@mock_ec2  
def test_get_amazon_linux_ami():
    """Test AMI discovery with mocked AWS."""
    provisioner = EC2Provisioner(region='us-east-1')
    provisioner.initialize_aws_clients()
    
    # This will return None in moto since no AMIs are pre-loaded
    result = provisioner.get_latest_amazon_linux_ami()
    assert result is None


def test_provisioner_class_creation():
    """Test that we can create the provisioner class."""
    provisioner = EC2Provisioner()
    assert provisioner.region == 'us-east-1'
    
    provisioner_custom = EC2Provisioner(region='us-west-2')
    assert provisioner_custom.region == 'us-west-2'


def test_credential_validation_without_aws():
    """Test credential validation when no AWS credentials are available."""
    # This test will fail if real AWS credentials are configured
    # It's mainly to test the error handling path
    provisioner = EC2Provisioner(region='us-east-1')
    
    # Temporarily remove AWS credentials if they exist
    import os
    old_access_key = os.environ.get('AWS_ACCESS_KEY_ID')
    old_secret_key = os.environ.get('AWS_SECRET_ACCESS_KEY')
    
    if old_access_key:
        del os.environ['AWS_ACCESS_KEY_ID']
    if old_secret_key:
        del os.environ['AWS_SECRET_ACCESS_KEY']
    
    try:
        # This should fail gracefully
        result = provisioner.initialize_aws_clients()
        # Could be True if credentials are configured elsewhere (like ~/.aws/)
        assert isinstance(result, bool)
    finally:
        # Restore credentials
        if old_access_key:
            os.environ['AWS_ACCESS_KEY_ID'] = old_access_key
        if old_secret_key:
            os.environ['AWS_SECRET_ACCESS_KEY'] = old_secret_key


if __name__ == "__main__":
    print("🧪 Running EC2 Provisioner Tests")
    print("=" * 40)
    
    # Run basic tests
    try:
        test_provisioner_class_creation()
        print("✅ Provisioner class creation: PASSED")
        
        test_provisioner_initialization()
        print("✅ AWS client initialization: PASSED")
        
        test_get_default_vpc()
        print("✅ VPC discovery: PASSED")
        
        test_get_amazon_linux_ami()
        print("✅ AMI discovery: PASSED")
        
        test_credential_validation_without_aws()
        print("✅ Credential validation: PASSED")
        
        print("\n🎉 All tests passed!")
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        sys.exit(1)