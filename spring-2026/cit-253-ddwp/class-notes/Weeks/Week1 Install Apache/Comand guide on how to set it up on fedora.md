 a@ApacheLoom:~$ sudo dnf install httpd

We trust you have received the usual lecture from the local System
Administrator. It usually boils down to these three things:

    #1) Respect the privacy of others.
    #2) Think before you type.
    #3) With great power comes great responsibility.

For security reasons, the password you type will not be visible.

[sudo] password for a: 
Updating and loading repositories:
 Fedora 42 openh264 (From Cisco) - x86_64 100% |   2.3 KiB/s |   5.8 KiB |  00m03s
 RPM Fusion for Fedora 42 - Nonfree - Ste 100% |   2.1 KiB/s |   6.9 KiB |  00m03s
 RPM Fusion for Fedora 42 - Nonfree - NVI 100% |   5.1 KiB/s |  14.1 KiB |  00m03s
 Fedora 42 - x86_64                       100% |   7.4 MiB/s |  36.2 MiB |  00m05s
 Copr repo for PyCharm owned by phracek   100% |   1.1 KiB/s |   4.1 KiB |  00m04s
 google-chrome                            100% | 895.0   B/s |   3.3 KiB |  00m04s
 Fedora 42 - x86_64 - Updates             100% |   5.4 MiB/s |  25.2 MiB |  00m05s
Repositories loaded.
Package "httpd-2.4.66-1.fc42.x86_64" is already installed.

Nothing to do.
a@ApacheLoom:~$ sudo systemctl start httpd
a@ApacheLoom:~$ sudo systemctl enable httpd
Created symlink '/etc/systemd/system/multi-user.target.wants/httpd.service' → '/usr/lib/systemd/system/httpd.service'.
a@ApacheLoom:~$ love
bash: love: command not found...
Install package 'love' to provide command 'love'? [N/y] n


a@ApacheLoom:~$ sudo dnf install php php-mysqlnd
Updating and loading repositories:
Repositories loaded.
Package                            Arch      Version                             Repository              Size
Installing:
 php                               x86_64    8.4.16-1.fc42                       updates              0.0   B
 php-mysqlnd                       x86_64    8.4.16-1.fc42                       updates            381.9 KiB
Installing dependencies:
 nginx-filesystem                  noarch    2:1.28.1-3.fc42                     updates            141.0   B
 php-common                        x86_64    8.4.16-1.fc42                       updates              9.5 MiB
 php-pdo                           x86_64    8.4.16-1.fc42                       updates            242.2 KiB
Installing weak dependencies:
 php-cli                           x86_64    8.4.16-1.fc42                       updates             12.2 MiB
 php-fpm                           x86_64    8.4.16-1.fc42                       updates              6.2 MiB
 php-mbstring                      x86_64    8.4.16-1.fc42                       updates              1.2 MiB
 php-opcache                       x86_64    8.4.16-1.fc42                       updates              1.2 MiB
 php-sodium                        x86_64    8.4.16-1.fc42                       updates            109.5 KiB
 php-xml                           x86_64    8.4.16-1.fc42                       updates              2.1 MiB

Transaction Summary:
 Installing:        11 packages

Total size of inbound packages is 7 MiB. Need to download 7 MiB.
After this operation, 33 MiB extra will be used (install 33 MiB, remove 0 B).
Is this ok [y/N]: y
[ 1/11] php-0:8.4.16-1.fc42.x86_64                                   100% |  44.6 KiB/s |  12.6 KiB |  00m00s
[ 2/11] php-mysqlnd-0:8.4.16-1.fc42.x86_64                           100% | 275.0 KiB/s | 143.8 KiB |  00m01s
[ 3/11] php-pdo-0:8.4.16-1.fc42.x86_64                               100% | 371.2 KiB/s |  94.3 KiB |  00m00s
[ 4/11] php-common-0:8.4.16-1.fc42.x86_64                            100% |   1.0 MiB/s | 763.6 KiB |  00m01s
[ 5/11] php-mbstring-0:8.4.16-1.fc42.x86_64                          100% |   3.7 MiB/s | 536.4 KiB |  00m00s
[ 6/11] php-fpm-0:8.4.16-1.fc42.x86_64                               100% |   4.5 MiB/s |   2.0 MiB |  00m00s
[ 7/11] php-opcache-0:8.4.16-1.fc42.x86_64                           100% |   3.4 MiB/s | 521.9 KiB |  00m00s
[ 8/11] php-cli-0:8.4.16-1.fc42.x86_64                               100% |   4.8 MiB/s |   2.3 MiB |  00m00s
[ 9/11] php-sodium-0:8.4.16-1.fc42.x86_64                            100% | 431.1 KiB/s |  41.8 KiB |  00m00s
[10/11] nginx-filesystem-2:1.28.1-3.fc42.noarch                      100% | 138.2 KiB/s |  11.9 KiB |  00m00s
[11/11] php-xml-0:8.4.16-1.fc42.x86_64                               100% |   4.6 MiB/s | 647.7 KiB |  00m00s
-------------------------------------------------------------------------------------------------------------
[11/11] Total                                                        100% |   4.1 MiB/s |   7.0 MiB |  00m02s
Running transaction
Importing OpenPGP key 0x105EF944:
 UserID     : "Fedora (42) <fedora-42-primary@fedoraproject.org>"
 Fingerprint: B0F4950458F69E1150C6C5EDC8AC4916105EF944
 From       : file:///etc/pki/rpm-gpg/RPM-GPG-KEY-fedora-42-x86_64
Is this ok [y/N]: y
The key was successfully imported.
[ 1/13] Verify package files                                         100% | 733.0   B/s |  11.0   B |  00m00s
[ 2/13] Prepare transaction                                          100% |  84.0   B/s |  11.0   B |  00m00s
[ 3/13] Installing php-common-0:8.4.16-1.fc42.x86_64                 100% | 186.9 MiB/s |   9.5 MiB |  00m00s
[ 4/13] Installing php-pdo-0:8.4.16-1.fc42.x86_64                    100% |   1.4 MiB/s | 244.2 KiB |  00m00s
>>> Running sysusers scriptlet: nginx-filesystem-2:1.28.1-3.fc42.noarch                                      
>>> Finished sysusers scriptlet: nginx-filesystem-2:1.28.1-3.fc42.noarch                                     
>>> Scriptlet output:                                                                                        
>>> Creating group 'nginx' with GID 970.                                                                     
>>> Creating user 'nginx' (Nginx web server) with UID 970 and GID 970.                                       
>>>                                                                                                          
[ 5/13] Installing nginx-filesystem-2:1.28.1-3.fc42.noarch           100% |  55.5 KiB/s |   1.3 KiB |  00m00s
[ 6/13] Installing php-fpm-0:8.4.16-1.fc42.x86_64                    100% | 112.3 MiB/s |   6.2 MiB |  00m00s
[ 7/13] Installing php-mysqlnd-0:8.4.16-1.fc42.x86_64                100% |  12.9 MiB/s | 383.9 KiB |  00m00s
[ 8/13] Installing php-0:8.4.16-1.fc42.x86_64                        100% |  13.5 KiB/s | 124.0   B |  00m00s
[ 9/13] Installing php-cli-0:8.4.16-1.fc42.x86_64                    100% | 203.5 MiB/s |  12.2 MiB |  00m00s
[10/13] Installing php-mbstring-0:8.4.16-1.fc42.x86_64               100% |  59.0 MiB/s |   1.2 MiB |  00m00s
[11/13] Installing php-opcache-0:8.4.16-1.fc42.x86_64                100% |  52.4 MiB/s |   1.2 MiB |  00m00s
[12/13] Installing php-sodium-0:8.4.16-1.fc42.x86_64                 100% |   7.2 MiB/s | 110.3 KiB |  00m00s
[13/13] Installing php-xml-0:8.4.16-1.fc42.x86_64                    100% |   2.3 MiB/s |   2.1 MiB |  00m01s
Complete!
a@ApacheLoom:~$ sudo systemctl restart httpd
a@ApacheLoom:~$ sudo dnf install mariadb-server
Updating and loading repositories:
Repositories loaded.
Package                             Arch      Version                            Repository              Size
Installing:
 mariadb-server                     x86_64    3:10.11.15-1.fc42                  updates             77.6 MiB
Installing dependencies:
 mariadb                            x86_64    3:10.11.15-1.fc42                  updates             25.9 MiB
 mariadb-common                     noarch    3:10.11.15-1.fc42                  updates            185.8 KiB
 mariadb-errmsg                     noarch    3:10.11.15-1.fc42                  updates              3.0 MiB
 mysql-selinux                      noarch    1.0.14-1.fc42                      updates             49.9 KiB
 perl-DBD-MariaDB                   x86_64    1.24-1.fc42                        updates            383.0 KiB
 perl-DBI                           x86_64    1.647-1.fc42                       fedora               2.2 MiB
 perl-File-Copy                     noarch    2.41-519.fc42                      updates             19.6 KiB
 perl-Math-BigInt                   noarch    1:2.0040.01-1.fc42                 fedora             984.8 KiB
 perl-Math-Complex                  noarch    1.62-519.fc42                      updates             85.0 KiB
 perl-Sys-Hostname                  x86_64    1.25-519.fc42                      updates             15.8 KiB
Installing weak dependencies:
 mariadb-backup                     x86_64    3:10.11.15-1.fc42                  updates             21.9 MiB
 mariadb-client-utils               noarch    3:10.11.15-1.fc42                  updates            116.6 KiB
 mariadb-cracklib-password-check    x86_64    3:10.11.15-1.fc42                  updates             13.0 KiB
 mariadb-gssapi-server              x86_64    3:10.11.15-1.fc42                  updates             19.9 KiB
 mariadb-server-utils               noarch    3:10.11.15-1.fc42                  updates            106.6 KiB

Transaction Summary:
 Installing:        16 packages

Total size of inbound packages is 21 MiB. Need to download 21 MiB.
After this operation, 133 MiB extra will be used (install 133 MiB, remove 0 B).
Is this ok [y/N]: y
[ 1/16] mariadb-common-3:10.11.15-1.fc42.noarch                      100% |  87.9 KiB/s |  37.6 KiB |  00m00s
[ 2/16] mariadb-errmsg-3:10.11.15-1.fc42.noarch                      100% |   1.1 MiB/s | 261.0 KiB |  00m00s
[ 3/16] mysql-selinux-0:1.0.14-1.fc42.noarch                         100% | 558.6 KiB/s |  37.4 KiB |  00m00s
[ 4/16] mariadb-3:10.11.15-1.fc42.x86_64                             100% |   2.2 MiB/s |   1.8 MiB |  00m01s
[ 5/16] mariadb-cracklib-password-check-3:10.11.15-1.fc42.x86_64     100% | 260.0 KiB/s |  17.4 KiB |  00m00s
[ 6/16] mariadb-gssapi-server-3:10.11.15-1.fc42.x86_64               100% | 208.9 KiB/s |  18.0 KiB |  00m00s
[ 7/16] mariadb-server-utils-3:10.11.15-1.fc42.noarch                100% | 668.5 KiB/s |  55.5 KiB |  00m00s
[ 8/16] mariadb-server-3:10.11.15-1.fc42.x86_64                      100% |   7.7 MiB/s |  11.0 MiB |  00m01s
[ 9/16] mariadb-backup-3:10.11.15-1.fc42.x86_64                      100% |   7.0 MiB/s |   6.5 MiB |  00m01s
[10/16] mariadb-client-utils-3:10.11.15-1.fc42.noarch                100% | 473.1 KiB/s |  40.2 KiB |  00m00s
[11/16] perl-Math-Complex-0:1.62-519.fc42.noarch                     100% | 695.2 KiB/s |  45.9 KiB |  00m00s
[12/16] perl-DBD-MariaDB-0:1.24-1.fc42.x86_64                        100% |   2.0 MiB/s | 153.7 KiB |  00m00s
[13/16] perl-File-Copy-0:2.41-519.fc42.noarch                        100% | 376.6 KiB/s |  20.0 KiB |  00m00s
[14/16] perl-DBI-0:1.647-1.fc42.x86_64                               100% | 878.8 KiB/s | 812.9 KiB |  00m01s
[15/16] perl-Math-BigInt-1:2.0040.01-1.fc42.noarch                   100% | 416.1 KiB/s | 227.2 KiB |  00m01s
[16/16] perl-Sys-Hostname-0:1.25-519.fc42.x86_64                     100% | 314.2 KiB/s |  17.0 KiB |  00m00s
-------------------------------------------------------------------------------------------------------------
[16/16] Total                                                        100% |   7.1 MiB/s |  21.0 MiB |  00m03s
Running transaction
[ 1/18] Verify package files                                         100% | 390.0   B/s |  16.0   B |  00m00s
[ 2/18] Prepare transaction                                          100% | 120.0   B/s |  16.0   B |  00m00s
[ 3/18] Installing mariadb-common-3:10.11.15-1.fc42.noarch           100% |   7.8 MiB/s | 190.6 KiB |  00m00s
[ 4/18] Installing mariadb-3:10.11.15-1.fc42.x86_64                  100% | 540.6 MiB/s |  25.9 MiB |  00m00s
[ 5/18] Installing perl-Sys-Hostname-0:1.25-519.fc42.x86_64          100% |   1.1 MiB/s |  17.2 KiB |  00m00s
[ 6/18] Installing mariadb-errmsg-3:10.11.15-1.fc42.noarch           100% | 123.4 MiB/s |   3.0 MiB |  00m00s
[ 7/18] Installing perl-File-Copy-0:2.41-519.fc42.noarch             100% |   1.4 MiB/s |  20.2 KiB |  00m00s
[ 8/18] Installing perl-Math-Complex-0:1.62-519.fc42.noarch          100% |   5.2 MiB/s |  85.8 KiB |  00m00s
[ 9/18] Installing perl-Math-BigInt-1:2.0040.01-1.fc42.noarch        100% |  50.8 MiB/s | 988.8 KiB |  00m00s
[10/18] Installing perl-DBI-0:1.647-1.fc42.x86_64                    100% |  85.9 MiB/s |   2.2 MiB |  00m00s
[11/18] Installing perl-DBD-MariaDB-0:1.24-1.fc42.x86_64             100% |  14.5 MiB/s | 386.2 KiB |  00m00s
[12/18] Installing mysql-selinux-0:1.0.14-1.fc42.noarch              100% |   5.6 KiB/s |  50.5 KiB |  00m09s
>>> Running sysusers scriptlet: mariadb-server-3:10.11.15-1.fc42.x86_64                                      
>>> Finished sysusers scriptlet: mariadb-server-3:10.11.15-1.fc42.x86_64                                     
>>> Scriptlet output:                                                                                        
>>> Creating group 'mysql' with GID 969.                                                                     
>>> Creating user 'mysql' (MariaDB and MySQL Server) with UID 969 and GID 969.                               
>>>                                                                                                          
[13/18] Installing mariadb-server-3:10.11.15-1.fc42.x86_64           100% | 539.0 MiB/s |  77.6 MiB |  00m00s
[14/18] Installing mariadb-backup-3:10.11.15-1.fc42.x86_64           100% | 230.6 MiB/s |  21.9 MiB |  00m00s
[15/18] Installing mariadb-cracklib-password-check-3:10.11.15-1.fc42 100% |   1.5 KiB/s |  13.9 KiB |  00m09s
[16/18] Installing mariadb-gssapi-server-3:10.11.15-1.fc42.x86_64    100% | 355.3 KiB/s |  20.6 KiB |  00m00s
[17/18] Installing mariadb-server-utils-3:10.11.15-1.fc42.noarch     100% |   4.5 MiB/s | 110.3 KiB |  00m00s
[18/18] Installing mariadb-client-utils-3:10.11.15-1.fc42.noarch     100% | 135.0 KiB/s | 117.8 KiB |  00m01s
Complete!
a@ApacheLoom:~$ sudo systemctl start mariadb
a@ApacheLoom:~$ sudo systemctl enable mariadb
Created symlink '/etc/systemd/system/mysql.service' → '/usr/lib/systemd/system/mariadb.service'.
Created symlink '/etc/systemd/system/mysqld.service' → '/usr/lib/systemd/system/mariadb.service'.
Created symlink '/etc/systemd/system/multi-user.target.wants/mariadb.service' → '/usr/lib/systemd/system/mariadb.service'.
a@ApacheLoom:~$ sudo mysql_secure_installation

NOTE: RUNNING ALL PARTS OF THIS SCRIPT IS RECOMMENDED FOR ALL MariaDB
      SERVERS IN PRODUCTION USE!  PLEASE READ EACH STEP CAREFULLY!

In order to log into MariaDB to secure it, we'll need the current
password for the root user. If you've just installed MariaDB, and
haven't set the root password yet, you should just press enter here.

Enter current password for root (enter for none): 
OK, successfully used password, moving on...

Setting the root password or using the unix_socket ensures that nobody
can log into the MariaDB root user without the proper authorisation.

You already have your root account protected, so you can safely answer 'n'.

Switch to unix_socket authentication [Y/n] n
 ... skipping.

You already have your root account protected, so you can safely answer 'n'.

Change the root password? [Y/n] n
 ... skipping.

By default, a MariaDB installation has an anonymous user, allowing anyone
to log into MariaDB without having to have a user account created for
them.  This is intended only for testing, and to make the installation
go a bit smoother.  You should remove them before moving into a
production environment.

Remove anonymous users? [Y/n] y
 ... Success!

Normally, root should only be allowed to connect from 'localhost'.  This
ensures that someone cannot guess at the root password from the network.

Disallow root login remotely? [Y/n] y
 ... Success!

By default, MariaDB comes with a database named 'test' that anyone can
access.  This is also intended only for testing, and should be removed
before moving into a production environment.

Remove test database and access to it? [Y/n] y
 - Dropping test database...
 ... Success!
 - Removing privileges on test database...
 ... Success!

Reloading the privilege tables will ensure that all changes made so far
will take effect immediately.

Reload privilege tables now? [Y/n] y
 ... Success!

Cleaning up...

All done!  If you've completed all of the above steps, your MariaDB
installation should now be secure.

Thanks for using MariaDB!
a@ApacheLoom:~$ sudo dnf install phpmyadmin
Updating and loading repositories:
Repositories loaded.
Package                            Arch      Version                             Repository              Size
Installing:
 phpMyAdmin                        noarch    5.2.3-1.fc42                        updates             55.4 MiB
Installing dependencies:
 php-gd                            x86_64    8.4.16-1.fc42                       updates            133.8 KiB
 php-intl                          x86_64    8.4.16-1.fc42                       updates            583.1 KiB
 php-pecl-zip                      x86_64    1.22.7-1.fc42                       updates            168.6 KiB
 php-process                       x86_64    8.4.16-1.fc42                       updates            119.0 KiB

Transaction Summary:
 Installing:         5 packages

Total size of inbound packages is 9 MiB. Need to download 9 MiB.
After this operation, 56 MiB extra will be used (install 56 MiB, remove 0 B).
Is this ok [y/N]: y
[1/5] php-gd-0:8.4.16-1.fc42.x86_64                                  100% | 159.6 KiB/s |  52.4 KiB |  00m00s
[2/5] php-pecl-zip-0:1.22.7-1.fc42.x86_64                            100% | 724.2 KiB/s |  64.5 KiB |  00m00s
[3/5] php-intl-0:8.4.16-1.fc42.x86_64                                100% | 421.3 KiB/s | 177.8 KiB |  00m00s
[4/5] php-process-0:8.4.16-1.fc42.x86_64                             100% | 404.5 KiB/s |  45.7 KiB |  00m00s
[5/5] phpMyAdmin-0:5.2.3-1.fc42.noarch                               100% |   9.8 MiB/s |   9.0 MiB |  00m01s
-------------------------------------------------------------------------------------------------------------
[5/5] Total                                                          100% |   6.0 MiB/s |   9.3 MiB |  00m02s
Running transaction
[1/7] Verify package files                                           100% | 178.0   B/s |   5.0   B |  00m00s
[2/7] Prepare transaction                                            100% |  33.0   B/s |   5.0   B |  00m00s
[3/7] Installing php-process-0:8.4.16-1.fc42.x86_64                  100% |   5.7 MiB/s | 121.8 KiB |  00m00s
[4/7] Installing php-pecl-zip-0:1.22.7-1.fc42.x86_64                 100% |  11.3 MiB/s | 173.1 KiB |  00m00s
[5/7] Installing php-intl-0:8.4.16-1.fc42.x86_64                     100% |  51.8 MiB/s | 584.0 KiB |  00m00s
[6/7] Installing php-gd-0:8.4.16-1.fc42.x86_64                       100% |   5.1 MiB/s | 134.5 KiB |  00m00s
[7/7] Installing phpMyAdmin-0:5.2.3-1.fc42.noarch                    100% |  42.5 MiB/s |  56.3 MiB |  00m01s
Complete!
a@ApacheLoom:~$ sudo systemctl restart httpd
a@ApacheLoom:~$ 
