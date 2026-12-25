# ============================================================================
#  FORMAT - format.ionity.co.za - Cloudflare infrastructure (free tier only)
#  Author: Johan Wilhelm van Antwerp | Ionity Global (Pty) Ltd | Policy 986 AED
#  Scope: DNS record + optional Cloudflare Pages project. No paid features.
#
#  Usage:
#    export CLOUDFLARE_API_TOKEN=...
#    terraform init && terraform plan && terraform apply
#
#  Note: the live site is served by Firebase Hosting (free Spark) with the
#  CNAME pointing at ionity-format.web.app. If Cloudflare Pages is preferred,
#  set account_id and cname_target = "ionity-format.pages.dev".
# ============================================================================
terraform {
  required_version = ">= 1.6"
  required_providers {
    cloudflare = {
      source  = "cloudflare/cloudflare"
      version = "~> 4.0"
    }
  }
}

provider "cloudflare" {
  api_token = var.cloudflare_api_token
}

variable "cloudflare_api_token" {
  type        = string
  sensitive   = true
  description = "Cloudflare API token: Zone:DNS:Edit (ionity.co.za) + Account:Cloudflare Pages:Edit if Pages is enabled"
}

variable "zone_id" {
  type        = string
  default     = "d1c9e85783d714e3e3d5ebac4a558042"
  description = "Zone ID of ionity.co.za"
}

variable "account_id" {
  type        = string
  default     = ""
  description = "Cloudflare account ID (required only for the Coreflare Pages project)"
}

variable "project_name" {
  type    = string
  default = "ionity-format"
}

variable "cname_target" {
  type        = string
  default     = "ionity-format.web.app"
  description = "ionity-format.web.app (Firebase Hosting, current) or ionity-format.pages.dev (Cloudflare Pages)"
}

# --- DNS: format.ionity.co.za (CNAME, DNS-only so Firebase can issue its cert)
resource "cloudflare_record" "format_cname" {
  zone_id = var.zone_id
  name    = "format"
  type    = "CNAME"
  content = var.cname_target
  proxied = false
  ttl     = 1
}

# --- Cloudflare Pages project (free tier), created only when account_id set ---
resource "cloudflare_pages_project" "format" {
  count             = var.account_id == "" ? 0 : 1
  account_id        = var.account_id
  name              = var.project_name
  production_branch = "main"

  build_config {
    build_command   = ""
    destination_dir = "site/public"
  }
}

output "site_url" {
  value = "https://format.ionity.co.za"
}

output "cname_target" {
  value = var.cname_target
}
