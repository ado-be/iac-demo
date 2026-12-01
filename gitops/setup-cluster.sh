#!/usr/bin/env bash
# Lokálny Kubernetes (kind) + Argo CD. Spustiť RAZ pred prezentáciou (trvá pár minút).
set -euo pipefail

kind create cluster --name gitops-demo

kubectl create namespace argocd
kubectl apply -n argocd --server-side -f \
  https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml

echo "Čakám na Argo CD..."
kubectl -n argocd rollout status deploy/argocd-server --timeout=300s

kubectl apply -f "$(dirname "$0")/argocd/application.yaml"

echo
echo "Heslo do UI (user: admin):"
kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath='{.data.password}' | base64 -d; echo
echo "UI spustíš: kubectl -n argocd port-forward svc/argocd-server 8443:443  ->  https://localhost:8443"
