#!/usr/bin/env python3
"""Generate a comprehensive test PDF for RAG system testing."""

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_LEFT, TA_JUSTIFY
import os

def create_test_pdf():
    output_path = os.path.join(os.path.dirname(__file__), "kubernetes_troubleshooting.pdf")
    
    doc = SimpleDocTemplate(output_path, pagesize=letter,
                            topMargin=0.5*inch, bottomMargin=0.5*inch)
    
    styles = getSampleStyleSheet()
    styles['BodyText'].fontSize = 10
    styles['BodyText'].alignment = TA_JUSTIFY
    
    title_style = styles['Heading1']
    title_style.fontSize = 18
    title_style.alignment = TA_LEFT
    
    heading_style = styles['Heading2']
    heading_style.fontSize = 12
    
    story = []
    
    # Title
    story.append(Paragraph("Kubernetes Troubleshooting Guide", title_style))
    story.append(Spacer(1, 12))
    
    # Section 1: POD ISSUES
    story.append(Paragraph("SECTION 1: POD ISSUES", heading_style))
    story.append(Spacer(1, 6))
    
    story.append(Paragraph("<b>1.1 Pod Stuck in Pending State</b>", styles['BodyText']))
    story.append(Paragraph("""
    When a Pod remains in Pending status, it means Kubernetes cannot schedule the Pod to a Node. 
    Common causes include insufficient resources (CPU/Memory), improper node selectors, or 
    persistent volume issues. To diagnose, run: <code>kubectl describe pod [pod-name]</code> 
    and check the Events section. Look for messages like "Insufficient cpu", "Insufficient memory", 
    or "0/3 nodes are available". Solution: Add more nodes, increase node resources, or adjust 
    resource requests/limits in your Pod specification.
    """, styles['BodyText']))
    story.append(Spacer(1, 8))
    
    story.append(Paragraph("<b>1.2 Pod Stuck in ImagePullBackOff</b>", styles['BodyText']))
    story.append(Paragraph("""
    This status indicates Kubernetes failed to pull the container image. Common reasons include: 
    incorrect image name/tag, image not in the specified registry, network issues, or authentication 
    failures. Check with: <code>kubectl describe pod [pod-name]</code>. Solutions: Verify image URL, 
    ensure image exists in registry, check image pull secrets for private registries, 
    and verify network connectivity to the registry.
    """, styles['BodyText']))
    story.append(Spacer(1, 8))
    
    story.append(Paragraph("<b>1.3 Pod Crashing (CrashLoopBackOff)</b>", styles['BodyText']))
    story.append(Paragraph("""
    CrashLoopBackOff means the container is restarting repeatedly. This typically happens due to: 
    application errors, missing dependencies, OOM (Out of Memory) kills, or health check failures. 
    Check logs: <code>kubectl logs [pod-name]</code> and previous logs: 
    <code>kubectl logs [pod-name] --previous</code>. Common fixes: Review application logs for errors, 
    increase memory limits, fix application code, or adjust liveness/readiness probe settings.
    """, styles['BodyText']))
    story.append(Spacer(1, 12))
    
    # Section 2: SERVICE ISSUES
    story.append(Paragraph("SECTION 2: SERVICE ISSUES", heading_style))
    story.append(Spacer(1, 6))
    
    story.append(Paragraph("<b>2.1 Service Not Routing Traffic</b>", styles['BodyText']))
    story.append(Paragraph("""
    If your Service exists but pods cannot be reached, verify the following: Check endpoints exist: 
    <code>kubectl get endpoints [service-name]</code> - should show pod IPs. Verify selector matches 
    pod labels: <code>kubectl get service [service-name] -o yaml | grep -A5 selector</code>. 
    Ensure pods have matching labels and are in Ready state. Test connectivity from within cluster 
    using a debug pod: <code>kubectl run debug --image=busybox --rm -it -- sh</code> then 
    <code>wget [service-name].[namespace].svc.cluster.local</code>.
    """, styles['BodyText']))
    story.append(Spacer(1, 8))
    
    story.append(Paragraph("<b>2.2 DNS Resolution Issues</b>", styles['BodyText']))
    story.append(Paragraph("""
    DNS problems manifest as "server could not be resolved" errors. Check CoreDNS status: 
    <code>kubectl get pods -n kube-system -l k8s-app=kube-dns</code>. Test DNS from a pod: 
    <code>kubectl exec -it [pod-name] -- nslookup kubernetes.default</code>. Verify /etc/resolv.conf 
    in pod has correct search domain and nameserver IP. If CoreDNS is failing, check logs: 
    <code>kubectl logs -n kube-system -l k8s-app=kube-dns</code>. Common fix: Restart CoreDNS pods 
    or check for network policy blocking DNS.
    """, styles['BodyText']))
    story.append(Spacer(1, 12))
    
    # Section 3: NODE ISSUES
    story.append(Paragraph("SECTION 3: NODE ISSUES", heading_style))
    story.append(Spacer(1, 6))
    
    story.append(Paragraph("<b>3.1 Node Not Ready</b>", styles['BodyText']))
    story.append(Paragraph("""
    A Node shows NotReady status when the kubelet cannot communicate with the API server. 
    Check node status: <code>kubectl get nodes</code>. Describe the node: 
    <code>kubectl describe node [node-name]</code>. Common causes: kubelet stopped, 
    network partition, high memory pressure, disk pressure, or network issues. 
    Check kubelet logs: <code>journalctl -u kubelet -n 100</code>. 
    For disk/memory issues, free up space or add more nodes.
    """, styles['BodyText']))
    story.append(Spacer(1, 8))
    
    story.append(Paragraph("<b>3.2 Node Evictions</b>", styles['BodyText']))
    story.append(Paragraph("""
    Kubernetes evicts pods when node resources are exhausted. Eviction thresholds: 
    memory.available < 100Mi, nodefs.available < 10%, imagefs.available < 15%, 
    nodefs.inodesFree < 5%. Check if evictions are happening: 
    <code>kubectl get events --field-selector reason=Evicted</code>. 
    Solutions: Add more nodes, reduce pod resource requests, adjust eviction thresholds, 
    or clean up unused images and logs on nodes.
    """, styles['BodyText']))
    story.append(Spacer(1, 12))
    
    # Section 4: STORAGE ISSUES
    story.append(Paragraph("SECTION 4: STORAGE ISSUES", heading_style))
    story.append(Spacer(1, 6))
    
    story.append(Paragraph("<b>4.1 PVC Stuck in Pending</b>", styles['BodyText']))
    story.append(Paragraph("""
    PersistentVolumeClaims may get stuck pending due to: no matching StorageClass, 
    insufficient storage capacity, or StorageClass not available. Check: 
    <code>kubectl get pvc</code> and <code>kubectl describe pvc [pvc-name]</code>. 
    Verify StorageClass exists: <code>kubectl get sc</code>. 
    For dynamic provisioning, ensure the provisioner is running.
    """, styles['BodyText']))
    story.append(Spacer(1, 8))
    
    story.append(Paragraph("<b>4.2 Volume Mount Errors</b>", styles['BodyText']))
    story.append(Paragraph("""
    Common mount errors: "MountVolume.SetUp failed", "Unable to attach or mount volumes". 
    Check pod events: <code>kubectl describe pod [pod-name]</code>. 
    For NFS/CIFS issues, verify network connectivity and credentials. 
    For cloud storage, check cloud provider permissions and quota limits.
    """, styles['BodyText']))
    story.append(Spacer(1, 12))
    
    # Section 5: NETWORK ISSUES
    story.append(Paragraph("SECTION 5: NETWORK ISSUES", heading_style))
    story.append(Spacer(1, 6))
    
    story.append(Paragraph("<b>5.1 Pod Cannot Reach External Services</b>", styles['BodyText']))
    story.append(Paragraph("""
    If pods can't reach external IPs, check: CNI plugin status, pod network namespace, 
    and routing tables. Test from pod: <code>kubectl exec -it [pod-name] -- curl [external-ip]</code>. 
    Verify iptables rules on node: <code>iptables -L -n -t nat | grep [pod-ip]</code>. 
    Check if NetworkPolicy is blocking traffic. Common fix: Review CNI plugin logs 
    and network policies.
    """, styles['BodyText']))
    story.append(Spacer(1, 8))
    
    story.append(Paragraph("<b>5.2 Ingress Not Working</b>", styles['BodyText']))
    story.append(Paragraph("""
    Ingress issues: 404 errors, 503 service unavailable, or timeout. Check ingress status: 
    <code>kubectl describe ingress [ingress-name]</code>. Verify backend service exists and has endpoints: 
    <code>kubectl get endpoints [service-name]</code>. Test ingress controller is running: 
    <code>kubectl get pods -n ingress-nginx</code>. Check DNS is pointing to ingress IP. 
    For TLS issues, verify certificate is valid and properly configured.
    """, styles['BodyText']))
    story.append(Spacer(1, 12))
    
    # Section 6: HELPFUL COMMANDS
    story.append(Paragraph("SECTION 6: HELPFUL COMMANDS", heading_style))
    story.append(Spacer(1, 6))
    
    commands = """
    <b>Pod Management:</b><br/>
    kubectl get pods -A [List all pods in all namespaces]<br/>
    kubectl get pods -n [namespace] [List pods in namespace]<br/>
    kubectl describe pod [name] [Detailed pod info and events]<br/>
    kubectl logs [name] -f [Follow logs]<br/>
    kubectl logs [name] --previous [Previous container logs]<br/>
    kubectl exec -it [name] -- /bin/sh [Interactive shell]<br/>
    kubectl top pods [Resource usage]<br/><br/>
    
    <b>Node Management:</b><br/>
    kubectl get nodes [List nodes]<br/>
    kubectl describe node [name] [Node details and conditions]<br/>
    kubectl top nodes [Node resource usage]<br/>
    kubectl cordon [name] [Mark node unschedulable]<br/>
    kubectl drain [name] [Drain node for maintenance]<br/><br/>
    
    <b>Service Management:</b><br/>
    kubectl get svc -A [List all services]<br/>
    kubectl get endpoints [name] [Service endpoints]<br/>
    kubectl get ingress -A [List ingresses]<br/>
    kubectl port-forward svc/[name] 8080:80 [Port forward to service]<br/><br/>
    
    <b>Debugging:</b><br/>
    kubectl get events --sort-by='.lastTimestamp' [Recent events]<br/>
    kubectl cluster-info [Cluster information]<br/>
    kubectl api-resources [Available API resources]<br/>
    kubectl auth can-i [verb] [resource] [Check permissions]<br/>
    """
    story.append(Paragraph(commands, styles['BodyText']))
    story.append(Spacer(1, 12))
    
    # Section 7: BEST PRACTICES
    story.append(Paragraph("SECTION 7: BEST PRACTICES", heading_style))
    story.append(Spacer(1, 6))
    
    practices = """
    1. <b>Always check events first</b> - kubectl get events --sort-by='.lastTimestamp' shows recent issues<br/>
    2. <b>Use labels and selectors</b> - Organize resources and enable easy filtering<br/>
    3. <b>Set resource limits</b> - Prevent pods from consuming all node resources<br/>
    4. <b>Use readiness/liveness probes</b> - Ensure traffic only goes to healthy pods<br/>
    5. <b>Implement proper logging</b> - Use structured logging for better debugging<br/>
    6. <b>Monitor with Prometheus/Grafana</b> - Track metrics and set alerts<br/>
    7. <b>Use namespace isolation</b> - Separate workloads and environments<br/>
    8. <b>Regularly audit RBAC</b> - Ensure principle of least privilege<br/>
    9. <b>Backup etcd</b> - Regular backups of cluster state<br/>
    10. <b>Document troubleshooting steps</b> - Create runbooks for common issues
    """
    story.append(Paragraph(practices, styles['BodyText']))
    story.append(Spacer(1, 12))
    
    # Build PDF
    doc.build(story)
    print(f"Created: {output_path}")
    return output_path

if __name__ == "__main__":
    create_test_pdf()