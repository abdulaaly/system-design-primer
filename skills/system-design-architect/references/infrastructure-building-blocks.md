# Infrastructure Building Blocks

Source: `donnemartin/system-design-primer` (`README.md`).

## Domain Name System (DNS)

Translates domain names (e.g., `www.example.com`) to IP addresses hierarchically, with caching at browser, OS, ISP, and intermediate resolvers controlled by **TTL**.

- **Record types:**
  - `NS`: Authoritative name servers for the domain/subdomain.
  - `MX`: Mail exchange servers.
  - `A`: Maps hostname to IPv4 address.
  - `CNAME`: Maps alias to another canonical name (`example.com` -> `www.example.com`) or `A` record.
- **Traffic routing methods (e.g., Route 53, Cloudflare):**
  - **Weighted round robin:** Drain servers under maintenance, balance heterogeneous cluster sizes, A/B testing.
  - **Latency-based:** Route to lowest-latency region.
  - **Geolocation-based:** Route by client geography.
- **Disadvantages:**
  - Lookup latency (mitigated by TTL caching).
  - Propagation delays during record changes.
  - DDoS vulnerability on DNS providers can make services unreachable by name.

## Content Delivery Network (CDN)

Globally distributed proxy servers serving static assets (HTML/CSS/JS, images, video) — and sometimes dynamic content (e.g., CloudFront) — closer to users, reducing origin load and latency.

| Type | How Content Updates | Best Fit | Trade-Off |
| :--- | :--- | :--- | :--- |
| **Push CDN** | Origin uploads new/changed files directly and sets expiration. | Lower-traffic sites or infrequently changing assets. | Minimizes origin pull traffic, maximizes CDN storage usage and upload orchestration. |
| **Pull CDN** | CDN fetches from origin on first request and caches until **TTL** expires. | Heavy-traffic sites; only hot assets stay cached. | First request after miss/expiry is slower; redundant pulls if TTL expires before content changes. |

- **Disadvantages:**
  - Bandwidth/request costs (weigh against origin egress + server savings).
  - Stale content until TTL expires.
  - Requires rewriting static asset URLs to point to the CDN.

## Load Balancer

Distributes incoming client requests across compute/database pools, routes around unhealthy instances, prevents overload, and reduces SPOFs. Deploy multiple LBs in **active-passive** or **active-active** mode.

- **Key capabilities:**
  - **SSL termination:** Decrypt/encrypt at LB so backends avoid TLS CPU overhead and per-host X.509 certificate management.
  - **Session persistence:** Sticky routing via cookies if apps are not yet stateless.
  - **Routing policies:** Random, least loaded, session/cookies, round robin / weighted round robin, L4, L7.
- **Layer 4 vs. Layer 7:**
  - **L4 (Transport):** Routes using IP addresses and ports via NAT without inspecting payload. Lower CPU/latency.
  - **L7 (Application):** Inspects HTTP headers, paths, cookies, message body to route (e.g., video vs. billing servers). Slightly higher compute cost, much higher flexibility.
- **Horizontal Scaling via LB:** Scale out with commodity stateless servers rather than expensive vertical scaling.
  - *Disadvantages of horizontal scaling:* Cloning/deployment complexity; servers must be **stateless** (externalize sessions to Redis/Memcached or DB); downstream DBs and caches face more simultaneous connections.
- **Disadvantages of LBs:**
  - Can become a bottleneck if under-provisioned or misconfigured.
  - Adds architectural complexity; a single LB is itself a SPOF (redundant LBs add further complexity).

## Reverse Proxy (Web Server)

Centralizes internal services behind a unified public interface (e.g., NGINX, HAProxy) — useful even in front of a single backend server.

- **Benefits:** Security (hide backend IPs/topology, IP blacklisting, connection/rate limiting), flexibility (swap/scale backends behind same IP), SSL termination, response compression, caching, and serving static content directly.
- **LB vs. Reverse Proxy:** LBs distribute load across *multiple* servers serving the same role; a reverse proxy adds security, TLS, caching, and routing even with *one* backend. NGINX/HAProxy can perform both.
- **Disadvantages:** Adds complexity; a single reverse proxy is a SPOF requiring failover redundancy.

## Application Layer

Separating the **web tier** from the **application/platform tier** lets each scale independently (e.g., adding API servers without adding web servers) and enables asynchronous background workers.

- **Microservices:** Small, autonomous, independently deployable services aligned with single responsibility (e.g., user profile, follower, feed, search, photo upload) communicating via lightweight contracts.
- **Service Discovery:** Tools like **Consul**, **etcd**, and **ZooKeeper** track service names, addresses, and ports, paired with HTTP health checks and shared KV config storage.
- **Disadvantages:** Operational, deployment, and organizational complexity compared to a monolith.

## Security Basics

- **Encrypt in transit and at rest** (TLS externally/internally where needed; encrypted DB/object storage).
- **Sanitize all user inputs** exposed to users or queries to prevent **XSS** and **SQL injection**.
- **Use parameterized queries** (never string-interpolated SQL).
- **Principle of least privilege** (VPC public/private subnets, whitelisted ports only — e.g., 80/443 public, SSH restricted — and minimal IAM/DB permissions).
