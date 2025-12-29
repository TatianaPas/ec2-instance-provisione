#!/usr/bin/env python3
"""
Example usage of the EC2 Provisioner
Demonstrates different ways to use the provisioner programmatically
"""

from ec2_provisioner import EC2Provisioner
import logging

# Set up logging to see what's happening
logging.basicConfig(level=logging.INFO)

def example_basic_usage():
    """Basic usage example."""
    print("🔧 Basic Usage Example")
    print("-" * 30)
    
    # Create provisioner with default region (us-east-1)
    provisioner = EC2Provisioner()
    
    # Provision the instance
    results = provisioner.provision_ec2_instance()
    
    if results:
        print("✅ Success! Created resources:")
        for key, value in results.items():
            print(f"  {key}: {value}")
        return results
    else:
        print("❌ Provisioning failed")
        return None

def example_custom_region():
    """Example with custom region."""
    print("\n🌍 Custom Region Example")
    print("-" * 30)
    
    # Create provisioner with custom region
    provisioner = EC2Provisioner(region='us-west-2')
    
    # Just test the initialization without creating resources
    if provisioner.initialize_aws_clients():
        print("✅ Successfully connected to us-west-2")
        
        # Get VPC info
        vpc_id = provisioner.get_default_vpc()
        if vpc_id:
            print(f"✅ Found default VPC: {vpc_id}")
        else:
            print("⚠️  No default VPC found in us-west-2")
            
        # Get AMI info  
        ami_id = provisioner.get_latest_amazon_linux_ami()
        if ami_id:
            print(f"✅ Found Amazon Linux AMI: {ami_id}")
        else:
            print("⚠️  No Amazon Linux AMI found")
    else:
        print("❌ Failed to connect to us-west-2")

def example_step_by_step():
    """Example showing step-by-step provisioning."""
    print("\n🔄 Step-by-Step Example")
    print("-" * 30)
    
    provisioner = EC2Provisioner()
    
    # Step 1: Initialize
    print("Step 1: Initializing AWS clients...")
    if not provisioner.initialize_aws_clients():
        print("❌ Failed to initialize AWS clients")
        return
    print("✅ AWS clients initialized")
    
    # Step 2: Get VPC
    print("Step 2: Finding default VPC...")
    vpc_id = provisioner.get_default_vpc()
    if not vpc_id:
        print("❌ No default VPC found")
        return
    print(f"✅ Found VPC: {vpc_id}")
    
    # Step 3: Get AMI
    print("Step 3: Finding latest Amazon Linux AMI...")
    ami_id = provisioner.get_latest_amazon_linux_ami()
    if not ami_id:
        print("❌ No Amazon Linux AMI found")
        return
    print(f"✅ Found AMI: {ami_id}")
    
    # Step 4: Create Security Group
    print("Step 4: Creating security group...")
    sg_id = provisioner.create_security_group(vpc_id, "example-test-sg")
    if not sg_id:
        print("❌ Failed to create security group")
        return
    print(f"✅ Created security group: {sg_id}")
    
    print("\n🎯 Ready to create instance!")
    print("To complete the process, call:")
    print("instance_id = provisioner.create_ec2_instance(ami_id, sg_id)")
    
    return {
        'vpc_id': vpc_id,
        'ami_id': ami_id,
        'security_group_id': sg_id
    }

def main():
    """Run all examples."""
    print("🚀 EC2 Provisioner Examples")
    print("=" * 50)
    
    try:
        # Example 1: Basic usage (creates actual resources!)
        print("⚠️  Example 1 will create actual AWS resources and may incur charges.")
        response = input("Continue with basic example? (y/N): ")
        if response.lower() == 'y':
            example_basic_usage()
        else:
            print("Skipping basic example")
        
        # Example 2: Custom region (read-only)
        example_custom_region()
        
        # Example 3: Step by step (creates security group)
        print("\n⚠️  Example 3 will create a security group.")
        response = input("Continue with step-by-step example? (y/N): ")
        if response.lower() == 'y':
            example_step_by_step()
        else:
            print("Skipping step-by-step example")
            
    except KeyboardInterrupt:
        print("\n\n👋 Examples interrupted by user")
    except Exception as e:
        print(f"\n❌ Example failed: {e}")

if __name__ == "__main__":
    main()