FROM docker.m.daocloud.io/library/debian:bookworm-slim

RUN sed -i 's|deb.debian.org|mirrors.aliyun.com|g' \
	/etc/apt/sources.list.d/debian.sources \
&& apt-get update && apt-get install -y --no-install-recommends \
# bash vim nano less procps psmisc lsof iproute2 net-tools iputils-ping dnsutils traceroute \
# curl wget netcat-openbsd tcpdump iptables nftables zip unzip nmap python3 git \
bash iptables iproute2 net-tools iputils-ping netcat-openbsd tcpdump vim curl procps nginx \
&& rm -rf /var/lib/apt/lists/* \
&& echo '200 OK' > /var/www/html/index.html

# WORKDIR /root
# CMD ["sleep","infinity"]
