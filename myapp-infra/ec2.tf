resource "aws_instance" "app" {
  ami                         = data.aws_ami.amazon_linux_2023.id
  instance_type               = var.instance_type
  subnet_id                   = element(data.aws_subnets.default.ids, 0)
  key_name                    = var.key_name
  vpc_security_group_ids      = [aws_security_group.ec2_sg.id]
  iam_instance_profile        = aws_iam_instance_profile.app_profile.name

  # ↓↓↓—————  UPDATED USER-DATA  —————↓↓↓
  user_data = <<-EOF
    #!/bin/bash
    exec > >(tee /var/log/user-data.log | logger -t user-data -s) 2>&1
    set -euxo pipefail

    ######## 1. OS packages (dnf is native on AL2023) ########
    dnf update -y
    dnf install -y docker git jq aws-cli
    systemctl enable --now docker

    ######## 2. Restore secrets from SSM ########
    mkdir -p /home/ec2-user/.ssh
    aws ssm get-parameter --name /myapp/github_deploy_key --with-decryption \
        --query 'Parameter.Value' --output text | base64 -d \
        > /home/ec2-user/.ssh/id_ed25519
    chmod 600 /home/ec2-user/.ssh/id_ed25519
    chown ec2-user:ec2-user /home/ec2-user/.ssh/id_ed25519
    echo -e "Host github.com\n  IdentityFile ~/.ssh/id_ed25519\n  StrictHostKeyChecking accept-new" \
        >> /home/ec2-user/.ssh/config
    chown ec2-user:ec2-user /home/ec2-user/.ssh/config

    aws ssm get-parameter --name /myapp/envfile --with-decryption \
        --query 'Parameter.Value' --output text > /home/ec2-user/app.env
    chown ec2-user:ec2-user /home/ec2-user/app.env

    ######## 3. Clone, build, run ########
    cd /home/ec2-user
    sudo -u ec2-user git clone ${var.repo_url} app
    cd app
    docker build -t app .
    docker run -d --restart unless-stopped -p 80:80 \
      --env-file /home/ec2-user/app.env app

    ######## 4. Optional swap (prevents OOM on t2.medium) ########
    if ${var.enable_swap}; then
      fallocate -l ${var.swap_size_gb}G /swap
      chmod 600 /swap
      mkswap /swap
      swapon /swap
      echo '/swap none swap sw 0 0' >> /etc/fstab
    fi
  EOF

  tags = { Name = "docker-app" }
}
