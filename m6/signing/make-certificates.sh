#!/bin/zsh
# Make our own two test certificates. Run once: it never replaces an existing key.
# Private keys: signing/private (only this user can read them; not in the keychain). Certificates to give to Windows: signing/certificates.
set -euo pipefail
umask 077
here=${0:A:h}; ssl=/opt/homebrew/bin/openssl; keys=$here/private; certs=$here/certificates
[[ ! -e $keys && ! -e $certs ]] || { print -u2 "already made: $keys"; exit 1 }
mkdir $keys $certs; conf=$(mktemp); trap 'rm -f $conf' EXIT
make() {   # file name, name in the certificate, purposes
  print -rl -- '[req]' 'distinguished_name=n' 'x509_extensions=e' 'prompt=no' '[n]' "CN=$2" '[e]' 'basicConstraints=critical,CA:FALSE' \
    'keyUsage=critical,digitalSignature' "extendedKeyUsage=$3" 'subjectKeyIdentifier=hash' > $conf
  $ssl genpkey -quiet -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out $keys/$1.key.pem
  # Starts at the earliest date the firmware's clock can give (2020), so a wrong clock can't make it "not valid yet".
  $ssl req -x509 -new -config $conf -key $keys/$1.key.pem -sha256 -not_before 20200101000000Z -not_after 20361231235959Z -outform DER -out $certs/$1.cer
}
make WinonMac-Drivers 'WinonMac driver test certificate' codeSigning
make WinonMac-Interrupt-Driver 'WinonMac interrupt driver test certificate' codeSigning,1.3.6.1.4.1.311.61.5.1,1.3.6.1.4.1.311.76.5.20
chmod 755 $certs; chmod 644 $certs/*.cer
