#!/usr/bin/env bash
# Builds the Debian package from debian-package/.
# Sets file permissions explicitly, because uploads through the GitHub
# web interface do not keep executable bits.
set -euo pipefail
cd "$(dirname "$0")"
PKG=$(sed -n 's/^Package: //p' debian-package/DEBIAN/control)
VER=$(sed -n 's/^Version: //p' debian-package/DEBIAN/control)
for script in config preinst postinst prerm postrm; do
  if [ -f "debian-package/DEBIAN/$script" ]; then chmod 0755 "debian-package/DEBIAN/$script"; fi
done
for meta in control templates conffiles; do
  if [ -f "debian-package/DEBIAN/$meta" ]; then chmod 0644 "debian-package/DEBIAN/$meta"; fi
done
find debian-package -path debian-package/DEBIAN -prune -o -type d -exec chmod 0755 {} +
find debian-package -path debian-package/DEBIAN -prune -o -type f -exec chmod 0644 {} +
find debian-package/usr/sbin debian-package/usr/bin -type f -exec chmod 0755 {} + 2>/dev/null || true
# Never package Python caches.
find debian-package -name __pycache__ -prune -exec rm -rf {} +
mkdir -p dist
dpkg-deb --build --root-owner-group debian-package "dist/${PKG}_${VER}_all.deb"
echo "Built: dist/${PKG}_${VER}_all.deb"
