#!/bin/sh
set -eu

# Ensure /var/lib/snappymail is writable by www-data (82:82) before first boot
chown -R www-data:www-data /var/lib/snappymail
chmod 750 /var/lib/snappymail

# Bootstrap and deterministically configure SnappyMail (admin password,
# insecure HTTP cookies, SQLite contacts, and example.com -> mailserver).
su www-data -s /bin/sh -c 'php /tester-env-configure.php'

exec /entrypoint.sh
