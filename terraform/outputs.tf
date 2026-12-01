output "urls" {
  description = "Adresy bežiacich kontajnerov"
  value       = [for c in docker_container.app : "http://localhost:${c.ports[0].external}"]
}
