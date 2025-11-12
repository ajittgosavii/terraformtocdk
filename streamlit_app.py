import streamlit as st
import anthropic
import time
import json

# Page configuration
st.set_page_config(
    page_title="Terraform to AWS CDK Migration Tool",
    page_icon="🔄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1F4E78;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .info-box {
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .success-box {
        background-color: #d4edda;
        border-left: 4px solid #28a745;
    }
    .warning-box {
        background-color: #fff3cd;
        border-left: 4px solid #ffc107;
    }
    .info-box-blue {
        background-color: #d1ecf1;
        border-left: 4px solid #0c5460;
    }
    .code-header {
        background-color: #f8f9fa;
        padding: 0.5rem 1rem;
        border-radius: 0.5rem 0.5rem 0 0;
        font-weight: bold;
        margin-bottom: -1rem;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'conversion_history' not in st.session_state:
    st.session_state.conversion_history = []
if 'migration_step' not in st.session_state:
    st.session_state.migration_step = 0

# Initialize Anthropic client
@st.cache_resource
def get_anthropic_client():
    """Initialize and cache the Anthropic client"""
    try:
        api_key = st.secrets["ANTHROPIC_API_KEY"]
        return anthropic.Anthropic(api_key=api_key)
    except Exception as e:
        st.error(f"Error initializing Anthropic client: {str(e)}")
        st.info("Please add your ANTHROPIC_API_KEY to Streamlit secrets")
        return None

def convert_terraform_to_cdk(terraform_code, language="typescript", detailed=True):
    """Convert Terraform code to AWS CDK using Claude Haiku"""
    client = get_anthropic_client()
    if not client:
        return None
    
    prompt = f"""You are an expert in both Terraform and AWS CDK. Convert the following Terraform code to AWS CDK in {language}.

Requirements:
1. Provide clean, production-ready CDK code
2. Use appropriate L2 or L3 constructs when available
3. Include proper imports
4. Add comments explaining key conversions
5. Maintain the same functionality as the Terraform code
6. Follow CDK best practices
{"7. Provide a detailed explanation of the migration steps and key differences" if detailed else ""}

Terraform Code:
```hcl
{terraform_code}
```

Please provide:
1. The converted CDK code
{"2. A detailed explanation of what changed and why" if detailed else ""}
{"3. Any important considerations or caveats" if detailed else ""}
"""

    try:
        with st.spinner('🔄 Converting with Claude Haiku...'):
            message = client.messages.create(
                model="claude-3-5-haiku-20241022",
                max_tokens=4096,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            return message.content[0].text
    except Exception as e:
        st.error(f"Error during conversion: {str(e)}")
        return None

def generate_migration_plan(terraform_code):
    """Generate a step-by-step migration plan"""
    client = get_anthropic_client()
    if not client:
        return None
    
    prompt = f"""Analyze this Terraform code and create a detailed migration plan to AWS CDK.

Terraform Code:
```hcl
{terraform_code}
```

Provide:
1. List of resources to migrate
2. Recommended migration order
3. Risk assessment for each resource
4. Estimated complexity (Low/Medium/High)
5. Key considerations
6. Testing recommendations

Format as a structured plan."""

    try:
        with st.spinner('📋 Generating migration plan...'):
            message = client.messages.create(
                model="claude-3-5-haiku-20241022",
                max_tokens=2048,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            return message.content[0].text
    except Exception as e:
        st.error(f"Error generating plan: {str(e)}")
        return None

def analyze_terraform_complexity(terraform_code):
    """Analyze the complexity of the Terraform code"""
    client = get_anthropic_client()
    if not client:
        return None
    
    prompt = f"""Analyze the following Terraform code and provide a complexity assessment.

Terraform Code:
```hcl
{terraform_code}
```

Provide:
1. Overall complexity score (1-10)
2. Number and type of resources
3. Dependencies identified
4. Potential migration challenges
5. Recommended approach (Greenfield/Import/Hybrid)

Keep response concise and structured."""

    try:
        message = client.messages.create(
            model="claude-3-5-haiku-20241022",
            max_tokens=1024,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        return message.content[0].text
    except Exception as e:
        st.error(f"Error analyzing complexity: {str(e)}")
        return None

# Sidebar
with st.sidebar:
    st.image("https://raw.githubusercontent.com/aws/aws-cdk/main/logo/default-256-dark.png", width=200)
    st.markdown("### 🔄 Migration Tool")
    st.markdown("Convert Terraform infrastructure to AWS CDK using AI")
    
    st.markdown("---")
    
    st.markdown("### ⚙️ Settings")
    target_language = st.selectbox(
        "Target CDK Language",
        ["typescript", "python", "java", "csharp"],
        index=0
    )
    
    detailed_output = st.checkbox("Detailed Explanation", value=True)
    
    st.markdown("---")
    
    st.markdown("### 📚 Resources")
    st.markdown("""
    - [AWS CDK Docs](https://docs.aws.amazon.com/cdk/)
    - [CDK Workshop](https://cdkworkshop.com/)
    - [Construct Hub](https://constructs.dev/)
    - [Former2](https://former2.com/)
    """)
    
    st.markdown("---")
    
    st.markdown("### 📊 Session Stats")
    st.metric("Conversions", len(st.session_state.conversion_history))

# Main content
st.markdown('<div class="main-header">🔄 Terraform to AWS CDK Migration Tool</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">AI-powered infrastructure code conversion using Claude Haiku</div>', unsafe_allow_html=True)

# Create tabs
tab1, tab2, tab3, tab4 = st.tabs(["🔧 Convert Code", "📋 Migration Plan", "📊 Complexity Analysis", "📖 Examples"])

# Tab 1: Convert Code
with tab1:
    st.markdown("### Convert Your Terraform Code")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("#### Terraform Input (HCL)")
        terraform_input = st.text_area(
            "Paste your Terraform code here:",
            height=400,
            placeholder="""resource "aws_s3_bucket" "my_bucket" {
  bucket = "my-app-bucket"
  
  tags = {
    Environment = "Production"
    Purpose     = "Data Storage"
  }
}""",
            key="terraform_input"
        )
        
        col_btn1, col_btn2, col_btn3 = st.columns([1, 1, 1])
        with col_btn1:
            convert_button = st.button("🚀 Convert to CDK", type="primary", use_container_width=True)
        with col_btn2:
            clear_button = st.button("🗑️ Clear", use_container_width=True)
        with col_btn3:
            if st.button("📋 Load Example", use_container_width=True):
                st.session_state.terraform_input = """resource "aws_instance" "web_server" {
  ami           = "ami-0c55b159cbfafe1f0"
  instance_type = "t3.micro"
  
  tags = {
    Name = "WebServer"
    Environment = "Production"
  }
}"""
                st.rerun()
    
    with col2:
        st.markdown(f"#### CDK Output ({target_language.title()})")
        
        if clear_button:
            st.session_state.terraform_input = ""
            st.rerun()
        
        if convert_button and terraform_input:
            result = convert_terraform_to_cdk(terraform_input, target_language, detailed_output)
            
            if result:
                # Save to history
                st.session_state.conversion_history.append({
                    'timestamp': time.time(),
                    'terraform': terraform_input,
                    'cdk': result,
                    'language': target_language
                })
                
                # Display result
                st.code(result, language=target_language)
                
                # Download button
                st.download_button(
                    label="📥 Download CDK Code",
                    data=result,
                    file_name=f"converted_cdk.{target_language}",
                    mime="text/plain"
                )
                
                st.success("✅ Conversion completed successfully!")
        elif convert_button:
            st.warning("⚠️ Please enter Terraform code to convert")
        else:
            st.info("👈 Enter your Terraform code and click Convert to see the CDK output here")
    
    # Show conversion tips
    with st.expander("💡 Conversion Tips & Best Practices"):
        st.markdown("""
        **Before Converting:**
        - Ensure your Terraform code is valid and tested
        - Start with simple resources before complex configurations
        - Have your AWS account credentials ready for testing
        
        **After Converting:**
        - Review the generated CDK code carefully
        - Test in a non-production environment first
        - Use `cdk diff` to preview changes before deployment
        - Implement proper error handling and validation
        
        **Best Practices:**
        - Leverage L2/L3 constructs for better abstractions
        - Use proper typing and interfaces
        - Implement comprehensive testing (unit and integration)
        - Follow CDK coding standards for your language
        - Document your infrastructure code properly
        """)

# Tab 2: Migration Plan
with tab2:
    st.markdown("### Generate Migration Plan")
    st.markdown("Get a detailed step-by-step plan for migrating your Terraform infrastructure to CDK")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("#### Terraform Code to Analyze")
        terraform_plan_input = st.text_area(
            "Paste your Terraform code:",
            height=400,
            placeholder="Enter Terraform code to analyze...",
            key="terraform_plan_input"
        )
        
        if st.button("📋 Generate Migration Plan", type="primary", use_container_width=True):
            if terraform_plan_input:
                plan = generate_migration_plan(terraform_plan_input)
                if plan:
                    st.session_state.migration_plan = plan
            else:
                st.warning("⚠️ Please enter Terraform code to analyze")
    
    with col2:
        st.markdown("#### Migration Plan")
        if 'migration_plan' in st.session_state:
            st.markdown(st.session_state.migration_plan)
            
            st.download_button(
                label="📥 Download Migration Plan",
                data=st.session_state.migration_plan,
                file_name="migration_plan.md",
                mime="text/markdown"
            )
        else:
            st.info("👈 Generate a migration plan to see recommendations here")
    
    # Migration phases
    with st.expander("📊 Understanding Migration Phases"):
        st.markdown("""
        ### Six-Phase Migration Approach
        
        **Phase 1: Assessment & Planning (2-4 weeks)**
        - Infrastructure inventory
        - Risk assessment
        - Strategy definition
        
        **Phase 2: Foundation Setup (1-2 weeks)**
        - CDK environment configuration
        - CI/CD setup
        - Team training
        
        **Phase 3: Migration Execution (Variable)**
        - Pilot migration
        - Resource import strategy
        - State management transition
        
        **Phase 4: Progressive Rollout (4-12 weeks)**
        - Environment progression (Dev → QA → Staging → Prod)
        - Production migration
        - Complex dependencies
        
        **Phase 5: Validation & Optimization (2-3 weeks)**
        - Comprehensive testing
        - Documentation
        - Knowledge transfer
        
        **Phase 6: Decommissioning (1 week)**
        - Terraform cleanup
        - Final validation
        - Sign-off
        """)

# Tab 3: Complexity Analysis
with tab3:
    st.markdown("### Analyze Migration Complexity")
    st.markdown("Understand the complexity and challenges of migrating your infrastructure")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("#### Terraform Code")
        terraform_analysis_input = st.text_area(
            "Paste your Terraform code:",
            height=400,
            placeholder="Enter Terraform code to analyze complexity...",
            key="terraform_analysis_input"
        )
        
        if st.button("🔍 Analyze Complexity", type="primary", use_container_width=True):
            if terraform_analysis_input:
                analysis = analyze_terraform_complexity(terraform_analysis_input)
                if analysis:
                    st.session_state.complexity_analysis = analysis
            else:
                st.warning("⚠️ Please enter Terraform code to analyze")
    
    with col2:
        st.markdown("#### Complexity Analysis")
        if 'complexity_analysis' in st.session_state:
            st.markdown(st.session_state.complexity_analysis)
        else:
            st.info("👈 Analyze your Terraform code to see complexity assessment here")
    
    # Risk matrix
    with st.expander("⚠️ Risk Assessment Matrix"):
        st.markdown("""
        ### Migration Risk Levels
        
        | Risk Level | Resources | Approach |
        |-----------|-----------|----------|
        | 🟢 Low | S3, CloudWatch Logs, IAM Roles | Direct import or greenfield |
        | 🟡 Medium | Lambda, API Gateway, SNS/SQS | Careful validation, staged rollout |
        | 🔴 High | Databases, Load Balancers, VPCs | Import-only, extensive testing |
        | ⚫ Critical | Production data stores | Detailed planning, full backup |
        
        ### Mitigation Strategies
        - Always start with non-production environments
        - Use resource import for stateful resources
        - Maintain comprehensive backups
        - Implement rollback procedures
        - Test thoroughly before production
        """)

# Tab 4: Examples
with tab4:
    st.markdown("### Common Migration Examples")
    st.markdown("Explore side-by-side comparisons of Terraform and CDK code")
    
    example_type = st.selectbox(
        "Select an example:",
        ["S3 Bucket", "EC2 Instance", "Lambda Function", "DynamoDB Table", "VPC Setup"]
    )
    
    examples = {
        "S3 Bucket": {
            "terraform": """resource "aws_s3_bucket" "my_bucket" {
  bucket = "my-app-bucket"
  
  tags = {
    Environment = "Production"
    Purpose     = "Data Storage"
  }
}

resource "aws_s3_bucket_versioning" "my_bucket_versioning" {
  bucket = aws_s3_bucket.my_bucket.id
  
  versioning_configuration {
    status = "Enabled"
  }
}""",
            "typescript": """import * as s3 from 'aws-cdk-lib/aws-s3';
import { Stack, RemovalPolicy, Tags } from 'aws-cdk-lib';

const bucket = new s3.Bucket(this, 'MyBucket', {
  bucketName: 'my-app-bucket',
  versioned: true,
  removalPolicy: RemovalPolicy.RETAIN,
});

// Add tags
Tags.of(bucket).add('Environment', 'Production');
Tags.of(bucket).add('Purpose', 'Data Storage');""",
            "python": """from aws_cdk import (
    Stack,
    RemovalPolicy,
    Tags,
    aws_s3 as s3
)

bucket = s3.Bucket(
    self, 'MyBucket',
    bucket_name='my-app-bucket',
    versioned=True,
    removal_policy=RemovalPolicy.RETAIN
)

# Add tags
Tags.of(bucket).add('Environment', 'Production')
Tags.of(bucket).add('Purpose', 'Data Storage')"""
        },
        "EC2 Instance": {
            "terraform": """resource "aws_instance" "web_server" {
  ami           = "ami-0c55b159cbfafe1f0"
  instance_type = "t3.micro"
  
  tags = {
    Name = "WebServer"
    Environment = "Production"
  }
}""",
            "typescript": """import * as ec2 from 'aws-cdk-lib/aws-ec2';

const instance = new ec2.Instance(this, 'WebServer', {
  instanceType: ec2.InstanceType.of(
    ec2.InstanceClass.T3,
    ec2.InstanceSize.MICRO
  ),
  machineImage: ec2.MachineImage.lookup({
    name: 'ami-0c55b159cbfafe1f0'
  }),
  vpc: vpc, // Assumes VPC is defined
});

Tags.of(instance).add('Name', 'WebServer');
Tags.of(instance).add('Environment', 'Production');""",
            "python": """from aws_cdk import aws_ec2 as ec2, Tags

instance = ec2.Instance(
    self, 'WebServer',
    instance_type=ec2.InstanceType.of(
        ec2.InstanceClass.BURSTABLE3,
        ec2.InstanceSize.MICRO
    ),
    machine_image=ec2.MachineImage.lookup(
        name='ami-0c55b159cbfafe1f0'
    ),
    vpc=vpc  # Assumes VPC is defined
)

Tags.of(instance).add('Name', 'WebServer')
Tags.of(instance).add('Environment', 'Production')"""
        },
        "Lambda Function": {
            "terraform": """resource "aws_lambda_function" "processor" {
  filename      = "lambda.zip"
  function_name = "data-processor"
  role          = aws_iam_role.lambda_role.arn
  handler       = "index.handler"
  runtime       = "nodejs18.x"
  
  environment {
    variables = {
      ENV = "production"
    }
  }
}""",
            "typescript": """import * as lambda from 'aws-cdk-lib/aws-lambda';
import * as path from 'path';

const fn = new lambda.Function(this, 'Processor', {
  functionName: 'data-processor',
  runtime: lambda.Runtime.NODEJS_18_X,
  handler: 'index.handler',
  code: lambda.Code.fromAsset(
    path.join(__dirname, '../lambda')
  ),
  environment: {
    ENV: 'production'
  }
});""",
            "python": """from aws_cdk import aws_lambda as _lambda
import os

fn = _lambda.Function(
    self, 'Processor',
    function_name='data-processor',
    runtime=_lambda.Runtime.NODEJS_18_X,
    handler='index.handler',
    code=_lambda.Code.from_asset(
        os.path.join(os.path.dirname(__file__), '../lambda')
    ),
    environment={
        'ENV': 'production'
    }
)"""
        },
        "DynamoDB Table": {
            "terraform": """resource "aws_dynamodb_table" "users" {
  name           = "Users"
  billing_mode   = "PAY_PER_REQUEST"
  hash_key       = "userId"
  
  attribute {
    name = "userId"
    type = "S"
  }
  
  tags = {
    Environment = "Production"
  }
}""",
            "typescript": """import * as dynamodb from 'aws-cdk-lib/aws-dynamodb';
import { RemovalPolicy, Tags } from 'aws-cdk-lib';

const table = new dynamodb.Table(this, 'UsersTable', {
  tableName: 'Users',
  partitionKey: {
    name: 'userId',
    type: dynamodb.AttributeType.STRING
  },
  billingMode: dynamodb.BillingMode.PAY_PER_REQUEST,
  removalPolicy: RemovalPolicy.RETAIN,
});

Tags.of(table).add('Environment', 'Production');""",
            "python": """from aws_cdk import (
    RemovalPolicy,
    Tags,
    aws_dynamodb as dynamodb
)

table = dynamodb.Table(
    self, 'UsersTable',
    table_name='Users',
    partition_key=dynamodb.Attribute(
        name='userId',
        type=dynamodb.AttributeType.STRING
    ),
    billing_mode=dynamodb.BillingMode.PAY_PER_REQUEST,
    removal_policy=RemovalPolicy.RETAIN
)

Tags.of(table).add('Environment', 'Production')"""
        },
        "VPC Setup": {
            "terraform": """resource "aws_vpc" "main" {
  cidr_block = "10.0.0.0/16"
  
  tags = {
    Name = "main-vpc"
  }
}

resource "aws_subnet" "public" {
  vpc_id     = aws_vpc.main.id
  cidr_block = "10.0.1.0/24"
  
  tags = {
    Name = "public-subnet"
  }
}""",
            "typescript": """import * as ec2 from 'aws-cdk-lib/aws-ec2';

const vpc = new ec2.Vpc(this, 'MainVpc', {
  vpcName: 'main-vpc',
  ipAddresses: ec2.IpAddresses.cidr('10.0.0.0/16'),
  maxAzs: 2,
  subnetConfiguration: [
    {
      cidrMask: 24,
      name: 'public',
      subnetType: ec2.SubnetType.PUBLIC,
    }
  ]
});""",
            "python": """from aws_cdk import aws_ec2 as ec2

vpc = ec2.Vpc(
    self, 'MainVpc',
    vpc_name='main-vpc',
    ip_addresses=ec2.IpAddresses.cidr('10.0.0.0/16'),
    max_azs=2,
    subnet_configuration=[
        ec2.SubnetConfiguration(
            cidr_mask=24,
            name='public',
            subnet_type=ec2.SubnetType.PUBLIC
        )
    ]
)"""
        }
    }
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<div class="code-header">🔶 Terraform (HCL)</div>', unsafe_allow_html=True)
        st.code(examples[example_type]["terraform"], language="hcl")
    
    with col2:
        st.markdown(f'<div class="code-header">🔷 CDK ({target_language.title()})</div>', unsafe_allow_html=True)
        st.code(examples[example_type].get(target_language, examples[example_type]["typescript"]), 
                language=target_language)
    
    # Key differences
    with st.expander("🔍 Key Differences Explained"):
        if example_type == "S3 Bucket":
            st.markdown("""
            **Terraform:**
            - Separate resources for bucket and versioning
            - Tag configuration inline
            - Explicit resource dependencies
            
            **CDK:**
            - Single construct with properties
            - Tags added using Tags.of() method
            - Implicit dependency management
            - Type-safe configuration
            - Built-in removal policy options
            """)
        elif example_type == "Lambda Function":
            st.markdown("""
            **Terraform:**
            - Requires pre-packaged deployment package
            - Manual role ARN reference
            - Environment variables in nested block
            
            **CDK:**
            - Automatic packaging from source directory
            - Type-safe runtime selection
            - Direct environment object
            - Automatic IAM role creation
            - Better IDE support for configuration
            """)
        elif example_type == "DynamoDB Table":
            st.markdown("""
            **Terraform:**
            - Attribute definitions required
            - String-based types
            - Manual capacity configuration
            
            **CDK:**
            - Type-safe attribute definitions
            - Enum-based attribute types
            - Simplified billing mode
            - Automatic global secondary index support
            - Built-in removal policies
            """)

# Footer
st.markdown("---")
col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    <div class="info-box info-box-blue">
        <b>💡 Pro Tip</b><br/>
        Start with non-critical resources and gradually migrate complex infrastructure
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="info-box warning-box">
        <b>⚠️ Important</b><br/>
        Always test CDK code in non-production environments before deploying
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="info-box success-box">
        <b>✅ Best Practice</b><br/>
        Use cdk diff before deployment to preview infrastructure changes
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; padding: 1rem;'>
    <b>Terraform to AWS CDK Migration Tool</b> | Powered by Claude Haiku 🤖<br/>
    Built with Streamlit | © 2024
</div>
""", unsafe_allow_html=True)
