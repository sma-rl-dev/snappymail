<?php
declare(strict_types=1);

$_ENV['SNAPPYMAIL_INCLUDE_AS_API'] = '1';
$_SERVER['SERVER_NAME'] = 'localhost';
$_SERVER['HTTP_HOST'] = 'localhost';

require '/snappymail/index.php';

$adminPassword = getenv('SNAPPYMAIL_ADMIN_PASSWORD') ?: 'SnappyAdmin123!';
$mailHost = getenv('MAILSERVER_HOST') ?: 'mailserver';

$oConfig = \RainLoop\Api::Config();
$oConfig->Set('security', 'allow_admin_panel', true);
$oConfig->Set('security', 'admin_login', 'admin');
$oConfig->SetPassword(new \SnappyMail\SensitiveString($adminPassword));
$oConfig->Set('security', 'force_https', false);
$oConfig->Set('labs', 'cookie_default_secure', false);
$oConfig->Set('labs', 'curl_verify_peer', false);

$oConfig->Set('contacts', 'enable', true);
$oConfig->Set('contacts', 'type', 'sqlite');
$oConfig->Set('contacts', 'allow_sync', false);

$oConfig->Set('ssl', 'verify_certificate', false);
$oConfig->Set('ssl', 'allow_self_signed', true);

$oConfig->Set('login', 'default_domain', 'example.com');
$oConfig->Set('login', 'fault_delay', 1);

if (!$oConfig->Save()) {
    fwrite(STDERR, "Failed to save application.ini\n");
    exit(1);
}

$passFile = APP_PRIVATE_DATA . 'admin_password.txt';
if (is_file($passFile)) {
    @unlink($passFile);
}

$domainConfig = [
    'IMAP' => [
        'host' => $mailHost,
        'port' => 143,
        'type' => 0,
        'timeout' => 60,
        'shortLogin' => false,
        'lowerLogin' => true,
        'ssl' => [
            'verify_peer' => false,
            'verify_peer_name' => false,
            'allow_self_signed' => true,
            'SNI_enabled' => false,
            'disable_compression' => true,
            'security_level' => 1,
        ],
    ],
    'SMTP' => [
        'host' => $mailHost,
        'port' => 587,
        'type' => 0,
        'timeout' => 60,
        'shortLogin' => false,
        'lowerLogin' => true,
        'useAuth' => true,
        'setSender' => false,
        'usePhpMail' => false,
        'ssl' => [
            'verify_peer' => false,
            'verify_peer_name' => false,
            'allow_self_signed' => true,
            'SNI_enabled' => false,
            'disable_compression' => true,
            'security_level' => 1,
        ],
    ],
    'Sieve' => [
        'enabled' => true,
        'host' => $mailHost,
        'port' => 4190,
        'type' => 0,
        'timeout' => 10,
        'shortLogin' => false,
        'lowerLogin' => true,
        'ssl' => [
            'verify_peer' => false,
            'verify_peer_name' => false,
            'allow_self_signed' => true,
            'SNI_enabled' => false,
            'disable_compression' => true,
            'security_level' => 1,
        ],
    ],
    'whiteList' => '',
];

$oDomain = \RainLoop\Model\Domain::fromArray('example.com', $domainConfig);
if (!$oDomain || !\RainLoop\Api::Actions()->DomainProvider()->Save($oDomain)) {
    fwrite(STDERR, "Failed to save domain example.com\n");
    exit(1);
}

echo "Configured SnappyMail (admin + sqlite contacts + example.com -> {$mailHost})\n";
