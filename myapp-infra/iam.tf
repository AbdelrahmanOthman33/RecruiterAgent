data "aws_iam_policy_document" "ec2_assume" {
  statement {
    effect = "Allow"
    actions = ["sts:AssumeRole"]

    principals {
      type        = "Service"
      identifiers = ["ec2.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "app_role" {
  name               = "ec2-app-ssm-role"
  assume_role_policy = data.aws_iam_policy_document.ec2_assume.json
}

resource "aws_iam_role_policy" "ssm_read" {
  name = "ssm-read-myapp"
  role = aws_iam_role.app_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect   = "Allow"
        Action   = ["ssm:GetParameter", "ssm:GetParameters", "ssm:GetParametersByPath"]
        Resource = [
          "arn:aws:ssm:${var.region}:${data.aws_caller_identity.self.account_id}:parameter/myapp/*"
        ]
      }
    ]
  })
}

resource "aws_iam_instance_profile" "app_profile" {
  name = "ec2-app-profile"
  role = aws_iam_role.app_role.name
}
