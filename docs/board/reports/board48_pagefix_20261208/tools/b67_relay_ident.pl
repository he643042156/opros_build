#!/usr/bin/perl
# Boot #67 behavioral identity: two read-only relay C0 01 queries + capture-only
# console sniff. Runs INSIDE the LXD xgser container (root). No power action,
# no CR injection. Records the second read honestly even if empty.
use strict;
use warnings;
use Fcntl qw(O_RDWR O_NOCTTY O_NONBLOCK F_GETFL F_SETFL);

my $relay = $ENV{WP12I_RELAY}   // '/dev/ttyUSB0';
my $con   = $ENV{WP12I_CONSOLE} // '/dev/ttyACM1';

my $rc = system('stty', '-F', $con, '115200', 'raw', '-echo', '-echoe',
                '-echok', '-echoctl', '-echoke', '-ixon', '-crtscts');
die "stty console rc=$rc" if $rc != 0;
$rc = system('stty', '-F', $relay, '9600', 'raw', '-echo', '-ixon',
             '-crtscts');
die "stty relay rc=$rc" if $rc != 0;

sysopen(my $c, $con, O_RDWR | O_NOCTTY) or die "open console: $!";
my $fl = fcntl($c, F_GETFL, 0);
fcntl($c, F_SETFL, $fl | O_NONBLOCK) or die "fcntl console";
my $cout = '';
my $end = time() + 1.5;
while (time() < $end) {
    my $n = sysread($c, my $buf, 65536);
    $cout .= $buf if defined $n && $n > 0;
    select(undef, undef, undef, 0.05);
}
close($c);
printf "console_bytes=%d console_hex_head=%s\n",
    length($cout), unpack('H*', substr($cout, 0, 64));

for my $round (1, 2) {
    sysopen(my $r, $relay, O_RDWR | O_NOCTTY) or die "open relay: $!";
    $fl = fcntl($r, F_GETFL, 0);
    fcntl($r, F_SETFL, $fl | O_NONBLOCK) or die "fcntl relay";
    my $n = syswrite($r, "\xC0\x01");
    my $reply = '';
    $end = time() + 1.0;
    while (time() < $end && length($reply) < 13) {
        my $k = sysread($r, my $buf, 64);
        $reply .= $buf if defined $k && $k > 0;
        select(undef, undef, undef, 0.05);
    }
    close($r);
    printf "relay_C001_read%d wrote=%s reply_len=%d hex=%s\n",
        $round, (defined $n ? $n : 'undef'), length($reply),
        unpack('H*', $reply);
    select(undef, undef, undef, 0.4) if $round == 1;
}
