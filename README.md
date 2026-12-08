# cortex-demo-app

**Deliberately insecure** demo workload for the Cortex Cloud + OpenShift demo on `cortex-sno`. Lab only.

| Stage | What Cortex should find |
|---|---|
| Code (`app/app.py`) | Hard-coded AWS key (AWS's published example key, not real), unsafe `yaml.load`, `shell=True` command injection, Flask debug on |
| Dependencies (`requirements.txt`) | Old Flask/Werkzeug/Jinja2/PyYAML/requests/urllib3 with known CVEs |
| Image (`Dockerfile`) | EOL `python:3.8-slim-buster` base |
| Kubernetes (`k8s/`) | `:latest` tag, no limits, writable root FS, password in env var, HTTP-only route |
| Runtime | Running pod in `cortex-demo` (connector + realtime agent) |
| Registry | Image in the SNO's internal registry (OpenShift registry scanning) |

## Layout
```
app/        Flask app, requirements, Dockerfile
k8s/        Deployment, Service, Route (kustomize, namespace cortex-demo); Argo CD syncs this
tekton/     Pipeline: clone -> cortex-scan (placeholder) -> buildah -> rollout restart
argocd/     Application pointing at k8s/
bootstrap/  Namespace (labelled for openshift-gitops) and the registry enablement script
```

## Setup on cortex-sno
```bash
export KUBECONFIG=~/lab/cortex-sno/build/auth/kubeconfig
oc whoami --show-server        # api.cortex-sno...

# 1. Internal registry (off by default on platform:none)
bash bootstrap/registry.sh

# 2. Namespace + pipeline, then the first build
oc apply -f bootstrap/namespace.yaml
oc apply -f tekton/pipeline.yaml
oc create -f tekton/pipelinerun.yaml
tkn pipelinerun logs -f -n cortex-demo --last      # or watch in the console: Pipelines

# 3. Argo CD deploys k8s/
oc apply -f argocd/application.yaml
oc get pods,route -n cortex-demo
```

The repo has to be on GitHub first (public is simplest; there are no real secrets in it):
`https://github.com/sdagostinoarrow-tech/cortex-demo-app`

## When the Cortex tenant exists
- Replace the `cortex-scan` task script with the Cortex CLI snippet from the console.
- Connect this GitHub repo in Cortex Application Security.
- Install the Kubernetes Connector on cortex-sno (platform: OpenShift, registry scanning on).
