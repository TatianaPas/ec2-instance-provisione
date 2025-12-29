#!/usr/bin/env python3
"""
Simple runner script that shows exactly what will happen
"""

from ec2_provisioner import EC2Provisioner

def main():
    print("🚀 EC2 Instance Provisioner")
    print("=" * 50)
    print("This will create:")
    print("  • 1 x t2.micro EC2 instance")
    print("  • 1 x Security Group (SSH access)")
    print("  • 1 x 10GB EBS volume")
    print("  • Tags: Service=test, Name=Test-Instance")
    print("  • Estimated cost: ~$0.01/hour (free tier eligible)")
    print()
    
    response = input("Continue? (y/N): ")
    if response.lower() != 'y':
        print("👋 Cancelled by user")
        return
    
    # Create provisioner
    provisioner = EC2Provisioner(region='us-east-1')
    
    # Provision instance
    results = provisioner.provision_ec2_instance()
    
    if results:
        print("\n✅ SUCCESS! Resources created:")
        print(f"📋 Instance ID: {results['instance_id']}")
        print(f"🔒 Security Group: {results['security_group_id']}")
        print(f"🌐 Public IP: {results['public_ip'] or 'Not assigned yet'}")
        print(f"🏠 VPC: {results['vpc_id']}")
        print(f"💿 AMI: {results['ami_id']}")
        
        if results['public_ip']:
            print(f"\n🔑 SSH Command (once you have a key pair):")
            print(f"ssh -i your-key.pem ec2-user@{results['public_ip']}")
        
        print(f"\n💰 Don't forget to terminate the instance when done!")
        print(f"aws ec2 terminate-instances --instance-ids {results['instance_id']}")
        
    else:
        print("\n❌ FAILED! Check the error messages above.")

if __name__ == "__main__":
    main()