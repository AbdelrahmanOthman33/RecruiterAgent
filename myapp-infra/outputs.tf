output "alb_dns_name" {
  description = "Public URL of the load balancer"
  value       = aws_lb.alb.dns_name
}

output "instance_id" {
  value = aws_instance.app.id
}
