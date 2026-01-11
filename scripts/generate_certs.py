import os
import sys
from pathlib import Path
from datetime import datetime, timedelta

try:
    from cryptography import x509
    from cryptography.x509.oid import NameOID
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import rsa
except ImportError:
    print("Error: 'cryptography' library not found. Please install it with 'pip install cryptography'")
    sys.exit(1)

def generate_self_signed_cert():
    # Use absolute path to project root
    root = Path(__file__).parent.parent.absolute()
    key_path = root / "key.pem"
    cert_path = root / "cert.pem"
    
    print(f"Target key path: {key_path}")
    print(f"Target cert path: {cert_path}")

    try:
        # Generate private key
        key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
        )

        # Generate certificate
        subject = issuer = x509.Name([
            x509.NameAttribute(NameOID.COUNTRY_NAME, u"RU"),
            x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, u"Moscow"),
            x509.NameAttribute(NameOID.LOCALITY_NAME, u"Moscow"),
            x509.NameAttribute(NameOID.ORGANIZATION_NAME, u"Lumina Tarot"),
            x509.NameAttribute(NameOID.COMMON_NAME, u"127.0.0.1"),
        ])

        cert = x509.CertificateBuilder().subject_name(
            subject
        ).issuer_name(
            issuer
        ).public_key(
            key.public_key()
        ).serial_number(
            x509.random_serial_number()
        ).not_valid_before(
            datetime.utcnow()
        ).not_valid_after(
            datetime.utcnow() + timedelta(days=365)
        ).add_extension(
            x509.SubjectAlternativeName([x509.DNSName(u"localhost"), x509.IPAddress(u"127.0.0.1")]),
            critical=False,
        ).sign(key, hashes.SHA256())

        # Write private key
        with open(key_path, "wb") as f:
            f.write(key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.TraditionalOpenSSL,
                encryption_algorithm=serialization.NoEncryption(),
            ))

        # Write certificate
        with open(cert_path, "wb") as f:
            f.write(cert.public_bytes(serialization.Encoding.PEM))

        if key_path.exists() and cert_path.exists():
            print(f"SUCCESS: Generated certs at {root}")
        else:
            print("ERROR: Files were not created for some reason.")
            
    except Exception as e:
        print(f"FAILED to generate certs: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    generate_self_signed_cert()
