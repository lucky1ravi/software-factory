# HTTPS with AWS's free address: CloudFront in front, the load balancer behind it.
# Between the two, traffic is plain HTTP inside AWS; with your own domain, give the
# load balancer a certificate and switch the origin to HTTPS.

resource "random_password" "origin" {
  length  = 40
  special = false
}

resource "aws_lb" "app" {
  name                       = local.name
  load_balancer_type         = "application"
  security_groups            = [aws_security_group.balancer.id]
  subnets                    = aws_subnet.public[*].id
  drop_invalid_header_fields = true
  enable_deletion_protection = var.environment == "production"
}

resource "aws_lb_target_group" "app" {
  name                 = local.name
  port                 = 8080
  protocol             = "HTTP"
  target_type          = "ip"
  vpc_id               = aws_vpc.main.id
  deregistration_delay = 30
  health_check {
    path    = "/actuator/health/readiness"
    matcher = "200"
  }
  # A sign-in is kept in the memory of the copy that made it, so a browser has to come
  # back to that copy. Without this, sign-in fails at random when two copies run.
  stickiness {
    type            = "lb_cookie"
    cookie_duration = 86400
  }
}

# Only requests that carry CloudFront's secret header get through.
resource "aws_lb_listener" "app" {
  load_balancer_arn = aws_lb.app.arn
  port              = 80
  protocol          = "HTTP"
  default_action {
    type = "fixed-response"
    fixed_response {
      content_type = "text/plain"
      status_code  = "403"
    }
  }
}

resource "aws_lb_listener_rule" "from_cloudfront" {
  listener_arn = aws_lb_listener.app.arn
  priority     = 10
  action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.app.arn
  }
  condition {
    http_header {
      http_header_name = "X-Origin-Secret"
      values           = [random_password.origin.result]
    }
  }
}

data "aws_cloudfront_cache_policy" "off" {
  name = "Managed-CachingDisabled"
}

data "aws_cloudfront_origin_request_policy" "all" {
  name = "Managed-AllViewer"
}

# Tells the browser to use HTTPS only, and adds the other usual safety headers.
data "aws_cloudfront_response_headers_policy" "safe" {
  name = "Managed-SecurityHeadersPolicy"
}

resource "aws_cloudfront_distribution" "app" {
  enabled         = true
  comment         = local.name
  price_class     = "PriceClass_200"
  http_version    = "http2and3"
  is_ipv6_enabled = true
  web_acl_id      = var.web_firewall ? aws_wafv2_web_acl.app[0].arn : null

  origin {
    domain_name = aws_lb.app.dns_name
    origin_id   = "app"
    custom_origin_config {
      http_port              = 80
      https_port             = 443
      origin_protocol_policy = "http-only"
      origin_ssl_protocols   = ["TLSv1.2"]
    }
    custom_header {
      name  = "X-Origin-Secret"
      value = random_password.origin.result
    }
  }

  default_cache_behavior {
    target_origin_id           = "app"
    response_headers_policy_id = data.aws_cloudfront_response_headers_policy.safe.id
    viewer_protocol_policy     = "redirect-to-https"
    allowed_methods            = ["GET", "HEAD", "OPTIONS", "PUT", "POST", "PATCH", "DELETE"]
    cached_methods             = ["GET", "HEAD"]
    cache_policy_id            = data.aws_cloudfront_cache_policy.off.id
    origin_request_policy_id   = data.aws_cloudfront_origin_request_policy.all.id
    compress                   = true
  }

  restrictions {
    geo_restriction {
      restriction_type = "none"
    }
  }

  viewer_certificate {
    cloudfront_default_certificate = true
  }
}
