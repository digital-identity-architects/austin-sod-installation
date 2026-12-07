<?php
// Quote request handler. Sends the form to the address below, then
// redirects back to the contact page with a status flag.
$to      = '{{quote_to_email}}';
$from    = 'no-reply@austin-sod-installation.com';
$back    = '/contact/';

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    header('Location: ' . $back);
    exit;
}

// Spam trap: real visitors never fill this hidden field.
if (!empty($_POST['website'])) {
    header('Location: ' . $back . '?sent=1#quote');
    exit;
}

function field($name, $max = 500) {
    $v = isset($_POST[$name]) ? trim((string) $_POST[$name]) : '';
    $v = str_replace(["\r", "\0"], '', $v);
    return mb_substr($v, 0, $max);
}

$name    = field('name', 100);
$phone   = field('phone', 40);
$email   = field('email', 150);
$address = field('address', 200);
$service = field('service', 80);
$grass   = field('grass', 80);
$size    = field('size', 40);
$message = field('message', 3000);

if ($name === '' || ($phone === '' && $email === '') || ($email !== '' && !filter_var($email, FILTER_VALIDATE_EMAIL))) {
    header('Location: ' . $back . '?error=fields#quote');
    exit;
}

$body = "New quote request from the website\n\n"
      . "Name:     $name\n"
      . "Phone:    $phone\n"
      . "Email:    $email\n"
      . "Address:  $address\n"
      . "Service:  $service\n"
      . "Grass:    $grass\n"
      . "Lawn size: $size\n\n"
      . "Message:\n$message\n\n"
      . "Sent " . date('Y-m-d H:i') . " from " . ($_SERVER['REMOTE_ADDR'] ?? 'unknown') . "\n";

$headers = "From: Austin Sod Website <$from>\r\n"
         . "Content-Type: text/plain; charset=UTF-8\r\n";
if ($email !== '') {
    $headers .= "Reply-To: " . str_replace(["\n", "\r"], '', $email) . "\r\n";
}

$subject = 'Quote request: ' . preg_replace('/[^\p{L}\p{N} .\'-]/u', '', $name);
$ok = mail($to, $subject, $body, $headers);

header('Location: ' . $back . ($ok ? '?sent=1' : '?error=send') . '#quote');
exit;
