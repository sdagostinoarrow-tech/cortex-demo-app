#!/usr/bin/env bash
# The internal image registry is Removed by default on platform:none clusters (like this SNO).
# Turn it on, backed by an RWO PVC on LVMS (so 1 replica + Recreate rollout).
set -euo pipefail

cat <<'EOF' | oc apply -f -
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: image-registry-storage
  namespace: openshift-image-registry
spec:
  accessModes: [ReadWriteOnce]
  resources:
    requests:
      storage: 50Gi
EOF

oc patch configs.imageregistry.operator.openshift.io cluster --type merge -p '{
  "spec": {
    "managementState": "Managed",
    "replicas": 1,
    "rolloutStrategy": "Recreate",
    "storage": { "pvc": { "claim": "image-registry-storage" } }
  }
}'

sleep 10
oc rollout status deployment/image-registry -n openshift-image-registry --timeout=5m
oc get pods,pvc -n openshift-image-registry
