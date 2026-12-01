"""Pulumi (Python): tá istá infra ako v ../terraform, ale v bežnom programovacom jazyku.

Spustenie:
    pulumi login --local          # stav lokálne, bez Pulumi Cloud účtu
    pulumi stack init dev
    pulumi config set replicas 2
    pulumi up
"""
import pulumi
import pulumi_docker as docker

config = pulumi.Config()
replicas = config.get_int("replicas") or 1
message = config.get("message") or "Ahoj z Pulumi!"
base_port = 9081  # iné porty ako Terraform, aby mohli bežať naraz

network = docker.Network("net", name="pulumi-demo-net")

image = docker.Image(
    "app-image",
    image_name="iac-demo-app:pulumi",
    build=docker.DockerBuildArgs(context="../app"),
    skip_push=True,  # len lokálny build, žiadny registry
)

# Obyčajný Python cyklus namiesto `count` – výhoda "skutočného" jazyka
containers = []
for i in range(replicas):
    c = docker.Container(
        f"app-{i}",
        name=f"pulumi-demo-app-{i}",
        image=image.image_name,
        envs=[f"MESSAGE={message}"],
        ports=[docker.ContainerPortArgs(internal=8080, external=base_port + i)],
        networks_advanced=[docker.ContainerNetworksAdvancedArgs(name=network.name)],
    )
    containers.append(c)

pulumi.export("urls", [f"http://localhost:{base_port + i}" for i in range(replicas)])
