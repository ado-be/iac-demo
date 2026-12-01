# Terraform / OpenTofu: lokálna "infra" v Dockeri – netreba cloudový účet.
# Spustenie: terraform init && terraform plan && terraform apply
# (alebo rovnako s príkazom `tofu`)

terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

provider "docker" {}

resource "docker_network" "demo" {
  name = "iac-demo-net"
}

resource "docker_image" "app" {
  name = "iac-demo-app:latest"
  build {
    context = "${path.module}/../app"
  }
}

# count = koľko kópií chceme -> zmeníme v demo a ukážeme plan
resource "docker_container" "app" {
  count = var.replicas
  name  = "iac-demo-app-${count.index}"
  image = docker_image.app.image_id

  env = ["MESSAGE=${var.message}"]

  ports {
    internal = 8080
    external = var.base_port + count.index
  }

  networks_advanced {
    name = docker_network.demo.name
  }
}
