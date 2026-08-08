"""
run.py — Application Entry Point
DCAS: Document Classification and Analytics System

Usage:
    python run.py                  # Development server
    gunicorn -w 4 run:app          # Production
"""

from app import create_app
import os
import socket

app = create_app()


def _get_local_ipv4_addresses():
    addresses = set()
    try:
        hostname = socket.gethostname()
        for info in socket.getaddrinfo(hostname, None, family=socket.AF_INET):
            addresses.add(info[4][0])
    except OSError:
        pass
    if not addresses:
        addresses.add('127.0.0.1')
    return sorted(addresses)


if __name__ == '__main__':
    host = os.environ.get('HOST', '0.0.0.0')
    port = int(os.environ.get('PORT', 5000))

    print('\n' + '=' * 50)
    print('  DCAS — Document Classification & Analytics')
    print('  Default login: admin@dcas.com / Admin@123')
    print('  Local browser: http://127.0.0.1:%d' % port)
    for ip in _get_local_ipv4_addresses():
        if ip != '127.0.0.1':
            print('  Mobile browser: http://%s:%d' % (ip, port))
    print('=' * 50 + '\n')

    app.run(debug=True, host=host, port=port)
