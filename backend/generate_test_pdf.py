#!/usr/bin/env python3
"""Generate a test PDF for RAG testing with Kubernetes troubleshooting content."""

import os

# Try to use reportlab if available, otherwise create text file
try:
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas
    from reportlab.lib.units import inch

    def create_pdf():
        c = canvas.Canvas("test_document.pdf", pagesize=letter)
        width, height = letter

        # Page 1 - Kubernetes Basics
        c.setFont("Helvetica-Bold", 18)
        c.drawString(1*inch, height - 1*inch, "Kubernetes Troubleshooting Guide")

        c.setFont("Helvetica", 12)
        y = height - 1.5*inch

        content = [
            "",
            "SECTION 1: POD ISSUES",
            "",
            "1.1 Pod Stuck in Pending State",
            "- Check if there are enough resources (CPU/Memory)",
            "- Run: kubectl describe pod <pod-name>",
            "- Check events: kubectl get events",
            "- Solution: Increase node resources or add more nodes",
            "",
            "1.2 Pod Stuck in ImagePullBackOff",
            "- Verify image name and tag are correct",
            "- Check if image exists in registry",
            "- Run: kubectl describe pod <pod-name>",
            "- Solution: Check image pull secrets if private registry",
            "",
            "1.3 Pod Crashing (CrashLoopBackOff)",
            "- Check logs: kubectl logs <pod-name>",
            "- Check previous logs: kubectl logs <pod-name> --previous",
            "- Common causes: Application errors, OOM, missing dependencies",
            "- Solution: Fix application code or adjust resource limits",
            "",
            "SECTION 2: SERVICE ISSUES",
            "",
            "2.1 Service Not Routing Traffic",
            "- Verify endpoints: kubectl get endpoints <service-name>",
            "- Check selector: kubectl get service <service-name> -o yaml",
            "- Ensure pods have matching labels",
            "- Test connectivity: kubectl run test --image=busybox --rm -it -- sh",
            "",
            "2.2 DNS Resolution Issues",
            "- Check DNS pod status: kubectl get pods -n kube-system -l k8s-app=kube-dns",
            "- Test DNS: nslookup kubernetes.default",
            "- Check /etc/resolv.conf in pod",
            "- Solution: Restart CoreDNS pods",
            "",
            "SECTION 3: NODE ISSUES",
            "",
            "3.1 Node Not Ready",
            "- Check node status: kubectl get nodes",
            "- Describe node: kubectl describe node <node-name>",
            "- Check kubelet logs: journalctl -u kubelet",
            "- Common causes: Disk pressure, Memory pressure, Network issues",
            "",
            "3.2 Eviction Issues",
            "- Check if node has enough memory",
            "- Eviction thresholds: memory.available < 100Mi",
            "- Solution: Free up space or add more nodes",
            "",
            "SECTION 4: COMMON COMMANDS",
            "",
            "kubectl get pods -A",
            "kubectl get events --sort-by='.lastTimestamp'",
            "kubectl logs <pod-name> -f",
            "kubectl describe pod <pod-name>",
            "kubectl exec -it <pod-name> -- /bin/sh",
            "kubectl top nodes",
            "kubectl top pods",
            "",
            "SECTION 5: HELPFUL TIPS",
            "",
            "- Always check events first: kubectl get events",
            "- Use -o wide for more details",
            "- Use --all-namespaces for cluster-wide view",
            "- Enable kubectl autocompletion",
            "- Use kubectl context for multiple clusters",
            "",
        ]

        for line in content:
            c.drawString(0.5*inch, y, line)
            y -= 15
            if y < 1*inch:
                c.showPage()
                c.setFont("Helvetica", 12)
                y = height - 1*inch

        c.save()
        print("Created: test_document.pdf")

except ImportError:
    # Fallback: create a text file
    content = """KUBERNETES TROUBLESHOOTING GUIDE

SECTION 1: POD ISSUES

1.1 Pod Stuck in Pending State
- Check if there are enough resources (CPU/Memory)
- Run: kubectl describe pod <pod-name>
- Check events: kubectl get events
- Solution: Increase node resources or add more nodes

1.2 Pod Stuck in ImagePullBackOff
- Verify image name and tag are correct
- Check if image exists in registry
- Run: kubectl describe pod <pod-name>
- Solution: Check image pull secrets if private registry

1.3 Pod Crashing (CrashLoopBackOff)
- Check logs: kubectl logs <pod-name>
- Check previous logs: kubectl logs <pod-name> --previous
- Common causes: Application errors, OOM, missing dependencies
- Solution: Fix application code or adjust resource limits

SECTION 2: SERVICE ISSUES

2.1 Service Not Routing Traffic
- Verify endpoints: kubectl get endpoints <service-name>
- Check selector: kubectl get service <service-name> -o yaml
- Ensure pods have matching labels
- Test connectivity: kubectl run test --image=busybox --rm -it -- sh

2.2 DNS Resolution Issues
- Check DNS pod status: kubectl get pods -n kube-system -l k8s-app=kube-dns
- Test DNS: nslookup kubernetes.default
- Check /etc/resolv.conf in pod
- Solution: Restart CoreDNS pods

SECTION 3: NODE ISSUES

3.1 Node Not Ready
- Check node status: kubectl get nodes
- Describe node: kubectl describe node <node-name>
- Check kubelet logs: journalctl -u kubelet
- Common causes: Disk pressure, Memory pressure, Network issues

3.2 Eviction Issues
- Check if node has enough memory
- Eviction thresholds: memory.available < 100Mi
- Solution: Free up space or add more nodes

SECTION 4: COMMON COMMANDS

kubectl get pods -A
kubectl get events --sort-by='.lastTimestamp'
kubectl logs <pod-name> -f
kubectl describe pod <pod-name>
kubectl exec -it <pod-name> -- /bin/sh
kubectl top nodes
kubectl top pods

SECTION 5: HELPFUL TIPS

- Always check events first: kubectl get events
- Use -o wide for more details
- Use --all-namespaces for cluster-wide view
- Enable kubectl autocompletion
- Use kubectl context for multiple clusters
"""
    with open("test_document.txt", "w") as f:
        f.write(content)
    print("Created: test_document.txt (rename to .md for upload)")

if __name__ == "__main__":
    create_pdf()