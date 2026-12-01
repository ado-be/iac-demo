# Demo: CI/CD · Infrastructure as Code · GitOps

Jedno malé repo, na ktorom ukážeme celý tok:

```
git push ──► CI (GitHub Actions / GitLab CI) ──► test ──► build image ──► push do registry
                                                                     │
                                                                     ▼
                                           commit nového tagu do gitops/k8s/deployment.yaml
                                                                     │
                     Argo CD (v klastri) sleduje Git ◄───────────────┘
                                │
                                ▼
                     Kubernetes = to, čo je v Gite
```

| Priečinok | Čo ukazuje |
|---|---|
| `app/` | Flask appka (`/`, `/health`) + 3 testy + Dockerfile |
| `.github/workflows/ci.yml` | GitHub Actions: test → build & push na GHCR → update manifestu |
| `.gitlab-ci.yml` | Tá istá pipeline v GitLab CI (na porovnanie) |
| `terraform/` | Terraform/OpenTofu – kontajnery v lokálnom Dockeri (bez cloudu) |
| `pulumi/` | Tá istá infra v Pythone (Pulumi) |
| `gitops/` | K8s manifesty + Argo CD Application + skript na kind klaster |

## Čo treba mať nainštalované (notebook, z ktorého sa prezentuje)

Docker, Git, Python 3.12, `terraform` (alebo `tofu`), `pulumi`, `kind`, `kubectl`, GitHub účet.

## Príprava (deň vopred!)

1. Vytvorte **verejné** GitHub repo a pushnite doň obsah tohto priečinka.
2. V `gitops/argocd/application.yaml` nahraďte `OWNER/REPO` vaším repom.
3. V repe: *Settings → Actions → General → Workflow permissions → Read and write*.
4. Pushnite niečo do `app/` → prebehne pipeline, na GHCR vznikne image.
   V *Packages* nastavte balík na **Public** (aby si ho kind vedel stiahnuť bez hesla).
5. `bash gitops/setup-cluster.sh` – vytvorí klaster a nainštaluje Argo CD.
6. `cd terraform && terraform init` a `cd pulumi && python -m venv venv && venv/bin/pip install -r requirements.txt && pulumi login --local && pulumi stack init dev`
   (init sťahuje providery – na cvičení môže byť pomalý internet).
7. Celé demo si raz prejdite nanečisto. Nahrajte si záložné video pre prípad, že zlyhá sieť.

---

## Scenár živého dema

### Demo 1 – CI (GitHub Actions) · ~6 min
1. Ukážte `ci.yml` – tri joby, `needs:` = závislosti, `if:` = len na `main`.
2. Vytvorte branch, v `app/app.py` pokazte `add` (`return a - b`), otvorte **Pull Request**.
3. V záložke *Actions* / v PR: červený `test`, `build` sa vôbec nespustí. → *„CI je bezpečnostná sieť.“*
4. Opravte, pushnite → zelené. Mergnite do `main` → beží `build` a `gitops-update`.
5. Ukážte nový commit od `github-actions[bot]` s novým tagom v `deployment.yaml`.
6. Krátko otvorte `.gitlab-ci.yml` vedľa → rovnaké koncepty, iná syntax (`stages`, `rules`, `services`).

### Demo 2 – IaC (Terraform → Pulumi) · ~8 min
```bash
cd terraform
terraform plan                 # čo SA STANE (nič ešte nevzniklo)
terraform apply                # vznikne sieť + image + 1 kontajner
curl localhost:8081            # {"message":"Ahoj z Terraformu!"}

terraform apply -var replicas=3      # plan ukáže "+2 to add" -> idempotencia, deklaratívnosť
docker rm -f iac-demo-app-1          # niekto "ručne" zmaže kontajner = DRIFT
terraform plan -var replicas=3       # Terraform zistí rozdiel a navrhne ho znova vytvoriť
terraform apply -var replicas=3
terraform destroy                    # upratanie
```
Potom Pulumi – rovnaký výsledok, ale Python (`for` cyklus, IDE doplňovanie, testy):
```bash
cd ../pulumi
pulumi config set replicas 2
pulumi preview                 # ekvivalent terraform plan
pulumi up
curl localhost:9081
pulumi destroy
```
Bonus: `cat terraform/terraform.tfstate | head` – čo je **state** a prečo ho v tíme dávame do remote backendu.

### Demo 3 – GitOps (Argo CD) · ~8 min
```bash
kubectl -n argocd port-forward svc/argocd-server 8443:443   # UI v prehliadači
kubectl get pods                                           # 2 pody
```
1. V **GitHub web UI** zmeňte `replicas: 2` → `4` v `gitops/k8s/deployment.yaml`, commit.
2. V Argo CD UI: *OutOfSync* → *Synced* (alebo kliknite *Refresh*, default polling je ~3 min). `kubectl get pods` → 4.
3. **Drift / self-heal:** `kubectl scale deploy demo-app --replicas=1` → Argo CD to do pár sekúnd vráti na 4.
4. **Rollback = `git revert`** posledného commitu → klaster sa vráti.
5. Pointa: *nikto nerobil `kubectl apply` ručne a CI nemá prístup do klastra* (pull model).

## Upratanie
```bash
kind delete cluster --name gitops-demo
```

## Časté problémy
- **Pody v `ImagePullBackOff`** – GHCR balík nie je Public, alebo ešte neprebehla pipeline (v manifeste je `OWNER/REPO`).
- **`gitops-update` zlyhá na push** – chýba *Read and write* oprávnenie workflowov (krok 3).
- **Port obsadený** – `terraform apply -var base_port=18081`.
- **Argo CD reaguje pomaly** – v UI dajte *Refresh*; polling Gitu je predvolene ~3 minúty.
