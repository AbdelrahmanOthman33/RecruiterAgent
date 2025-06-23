variable "region" {
  description = "AWS Region to deploy into"
  type        = string
  default     = "us-east-2"
}

variable "instance_type" {
  description = "EC2 instance size for the app"
  type        = string
  default     = "t2.medium"
}

variable "key_name" {
  description = "Name of an existing EC2 key pair for SSH (optional but handy)"
  type        = string
}

variable "repo_url" {
  description = "SSH or HTTPS URL of the Git repository that contains a Dockerfile"
  type        = string
}

variable "enable_swap" {
  description = "Create a 2-GiB swap file on first boot (true/false)"
  type        = bool
  default     = true
}

variable "swap_size_gb" {
  description = "Size of swap file in gigabytes (ignored when enable_swap=false)"
  type        = number
  default     = 2
}