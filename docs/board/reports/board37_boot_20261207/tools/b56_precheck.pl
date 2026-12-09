#!/usr/bin/perl
# Boot #56 behavioral identity precheck (runs INSIDE the xgser LXD container).
# Establishes/validates: relay channel /dev/ttyUSB0 (C0 01 -> c1..., 13 B)
# and console channel /dev/ttyACM1 (silent while board is powered off).
# READ-ONLY relay. No power ops. RAM-only.
use strict;
use warnings;
use Fcntl qw(O_RDWR O_NOCTTY O_NONBLOCK F_GETFL F_SETFL);

my $relay = '/dev/ttyUSB0';
my $con   = '/dev/ttyACM1';
my $rc = system('stty','-F',$relay,'9600','raw','-echo','-ixon','-crtscts');
die "stty relay rc=$rc\n" if $rc != 0;
$rc = system('stty','-F',$con,'115200','raw','-echo','-echoe','-echok',
             '-echoctl','-echoke','-ixon','-crtscts');
die "stty console rc=$rc\n" if $rc != 0;

sub sleep_frac { select(undef, undef, undef, $_[0]); }

# ---- console silence check (board is OFF; expect 0 bytes) ----
sysopen(my $c, $con, O_RDWR | O_NOCTTY) or die "open console: $!";
my $cf = fcntl($c, F_GETFL, 0);
defined $cf or die "fcntl console get";
fcntl($c, F_SETFL, $cf | O_NONBLOCK) or die "fcntl console set";
my $cb = 0;
my $chex = '';
my $cend = time() + 2.0;
while (time() < $cend) {
    my $k = sysread($c, my $buf, 4096);
    if (defined $k && $k > 0) {
        $cb += $k;
        $chex .= unpack('H*', $buf) if length($chex) < 128;
    }
    sleep_frac(0.05);
}
close($c);

# ---- relay identity query C0 01 (read-only) ----
sysopen(my $r, $relay, O_RDWR | O_NOCTTY) or die "open relay: $!";
my $rf = fcntl($r, F_GETFL, 0);
defined $rf or die "fcntl relay get";
fcntl($r, F_SETFL, $rf | O_NONBLOCK) or die "fcntl relay set";
my $n = syswrite($r, "\xC0\x01");
my $reply = '';
my $rend = time() + 1.5;
while (time() < $rend && length($reply) < 13) {
    my $k = sysread($r, my $buf, 64);
    if (defined $k && $k > 0) { $reply .= $buf; }
    sleep_frac(0.05);
}
close($r);
my $hex = unpack('H*', $reply);

print "CONSOLE_BYTES=$cb\n";
print "CONSOLE_HEX=" . ($chex eq '' ? '(none)' : $chex) . "\n";
print "RELAY_WROTE=" . (defined $n ? $n : 'undef') . "\n";
print "RELAY_REPLY_LEN=" . length($reply) . "\n";
print "RELAY_REPLY_HEX=" . ($hex eq '' ? '(none)' : $hex) . "\n";
my $ok = (defined $n && $n == 2 && length($reply) == 13 &&
          $reply =~ /^\xC1/);
print "IDENTITY=" . ($ok ? 'PASS' : 'FAIL') . "\n";
exit($ok ? 0 : 1);
