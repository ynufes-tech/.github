variable "github_token" {
  type      = string
  sensitive = true
}

provider "github" {
  owner = "ynufes-tech"
  token = var.github_token
}
