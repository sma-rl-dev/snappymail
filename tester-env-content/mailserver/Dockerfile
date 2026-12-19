FROM alpine:3.20

RUN apk add --no-cache \
    bash \
    dovecot \
    dovecot-lmtpd \
    dovecot-pigeonhole-plugin \
    postfix \
    supervisor

RUN addgroup -g 5000 maildata \
 && adduser -D -u 5000 -G maildata -h /var/mail/vhosts maildata \
 && mkdir -p /var/mail/vhosts/example.com /var/spool/postfix/private \
 && chown -R maildata:maildata /var/mail/vhosts

COPY dovecot.conf /etc/dovecot/dovecot.conf
COPY users /etc/dovecot/users
COPY main.cf /etc/postfix/main.cf
COPY supervisor.conf /etc/supervisor.conf
COPY entrypoint.sh /entrypoint.sh

RUN printf '\nsubmission inet n - n - - smtpd\n' >> /etc/postfix/master.cf \
 && chmod 640 /etc/dovecot/users \
 && chown root:dovecot /etc/dovecot/users \
 && chmod +x /entrypoint.sh

EXPOSE 25 143 587 4190

ENTRYPOINT ["/entrypoint.sh"]
