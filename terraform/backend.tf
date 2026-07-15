terraform {
  backend "gcs" {
    bucket = "ynufes-tech-gh-tf-state"
    prefix = "github-org"
  }
}
