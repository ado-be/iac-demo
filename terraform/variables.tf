variable "replicas" {
  description = "Počet kontajnerov aplikácie"
  type        = number
  default     = 1
}

variable "base_port" {
  description = "Prvý port na hoste (ďalšie kópie dostanú +1, +2, ...)"
  type        = number
  default     = 8081
}

variable "message" {
  description = "Text, ktorý vráti aplikácia na /"
  type        = string
  default     = "Ahoj z Terraformu!"
}
