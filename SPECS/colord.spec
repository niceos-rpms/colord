# RU: Сборка дополнительных печатных профилей требует colprof, много RAM и времени — для тестовых билдов не включаем.
# EN: Building additional print profiles requires colprof, lots of RAM and time — disabled for test builds.
%global enable_print_profiles 0

# RU: SANE-поддержка часто даёт AVC — по умолчанию выключено.
# EN: SANE support often triggers AVC — disabled by default.
%global enable_sane 0

# RU: GUI/GTK (session helper и user unit) — опционально.
# EN: GUI/GTK (session helper and user unit) — optional.
%bcond_with gui

Name:               colord
Version:            1.4.8
Release:            1%{?dist}
Summary:            Color daemon
Summary(ru):        Демон управления цветом

License:            GPL-2.0-or-later AND LGPL-2.1-or-later
URL:                https://www.freedesktop.org/software/colord/
Source0:            https://www.freedesktop.org/software/colord/releases/%{name}-%{version}.tar.xz
# Source1:            https://src.fedoraproject.org/rpms/colord/raw/rawhide/f/colord.sysusers

Packager:           NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:             NiceSOFT
Distribution:       NiceOS.Core
BugURL:             https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

BuildRequires:       color-filesystem
BuildRequires:       docbook5-style-xsl
BuildRequires:       gettext
BuildRequires:       gobject-introspection-devel
BuildRequires:       gtk-doc
BuildRequires:       libxslt
BuildRequires:       meson
BuildRequires:       pkgconfig(dbus-1)
BuildRequires:       pkgconfig(gio-unix-2.0)
BuildRequires:       pkgconfig(gudev-1.0)
BuildRequires:       pkgconfig(gusb) >= 0.2.7
BuildRequires:       pkgconfig(lcms2) >= 2.6
BuildRequires:       pkgconfig(libsystemd)
BuildRequires:       pkgconfig(polkit-gobject-1) >= 0.103
BuildRequires:       pkgconfig(sqlite3)
BuildRequires:       pkgconfig(systemd)
BuildRequires:       systemd
BuildRequires:       systemd-rpm-macros
BuildRequires:       vala

%if %{with gui}
BuildRequires:       pkgconfig(bash-completion)
%endif

%if 0%{?enable_sane}
BuildRequires:       pkgconfig(sane-backends)
%endif

Requires:            color-filesystem
%{?systemd_requires}
Requires:            %{name}-libs%{?_isa} = %{version}-%{release}

# RU: Само-обсолет для корректного multilib upgrade path.
# EN: Self-obsolete for correct multilib upgrade path.
Obsoletes:           %{name} < 0.1.27-3

# RU: Совместимость со старыми отдельными пакетами профилей.
# EN: Compatibility with older split-out profile packages.
Obsoletes:           shared-color-profiles <= 0.1.6-2
Provides:            shared-color-profiles
Obsoletes:           shared-color-profiles-extra <= 0.1.6-2
Provides:            shared-color-profiles-extra

%description
colord is a system daemon that maps color devices to color profiles in the
system context.

%description -l ru
colord — системный демон, который сопоставляет цветовые устройства с цветовыми
профилями в контексте системы.

%package libs
Summary:            Color daemon library
Summary(ru):        Библиотека colord

%description libs
Library files for colord.

%description -l ru libs
Библиотечные файлы для colord.

%package devel
Summary:            Development files for colord
Summary(ru):        Файлы для разработки colord
Requires:           %{name} = %{version}-%{release}
Requires:           %{name}-libs%{?_isa} = %{version}-%{release}
Obsoletes:          colorhug-client-devel <= 0.1.13

%description devel
Files for development with colord.

%description -l ru devel
Файлы для разработки программ с использованием colord.

%package devel-docs
Summary:            Developer documentation
Summary(ru):        Документация для разработчиков
BuildArch:          noarch
Requires:           %{name} = %{version}-%{release}

%description devel-docs
Developer documentation for colord.

%description -l ru devel-docs
Документация для разработчиков colord.

%package extra-profiles
Summary:            Extra color profiles
Summary(ru):        Дополнительные цветовые профили
BuildArch:          noarch
Requires:           %{name} = %{version}-%{release}

%description extra-profiles
Additional color profiles that are less commonly used.

%description -l ru extra-profiles
Дополнительные цветовые профили, которые используются реже обычных.

%package tests
Summary:            Installed tests data
Summary(ru):        Данные для установочных тестов

%description tests
Data files for installed tests.

%description -l ru tests
Файлы данных для установочных тестов.

%prep
%autosetup -p1

%build
# RU: Ограничение ~2 ГиБ, чтобы colprof работал чанками.
# EN: Limit to ~2 GiB so colprof can work in chunks.
ulimit -Sv 2000000

# RU: Печать профилей принудительно отключена в сборке (см. -Dprint_profiles=false).
# EN: Print profiles are force-disabled in the build (see -Dprint_profiles=false).
%meson \
    -Dtests=false \
    -Dvapi=true \
    -Dinstalled_tests=true \
    -Dprint_profiles=false \
%if 0%{?enable_sane}
    -Dsane=true \
%else
    -Dsane=false \
%endif
%if %{with gui}
    -Dbash_completion=true \
%else
    -Dbash_completion=false \
%endif
    -Ddaemon_user=colord

%meson_build

%install
%meson_install

# RU: Базы создаём в %post через tmpfiles/сам демон, а тут кладём как %ghost.
# EN: Databases are created in %post via tmpfiles/the daemon; keep paths as %ghost here.
install -m 0755 -d %{buildroot}%{_localstatedir}/lib/colord

%find_lang %{name}

%post
%systemd_post colord.service

%preun
%systemd_preun colord.service

%postun
%systemd_postun colord.service

%ldconfig_scriptlets libs

%files -f %{name}.lang
%license COPYING
%doc README.md AUTHORS NEWS
%{_libexecdir}/colord

%attr(755,colord,colord) %dir %{_localstatedir}/lib/colord
%attr(755,colord,colord) %dir %{_localstatedir}/lib/colord/icc
%ghost %attr(-,colord,colord) %{_localstatedir}/lib/colord/*.db

%{_bindir}/*
%{_datadir}/colord
%{_datadir}/dbus-1/interfaces/org.freedesktop.ColorManager*.xml
%{_datadir}/dbus-1/system-services/org.freedesktop.ColorManager.service
%{_datadir}/dbus-1/system.d/org.freedesktop.ColorManager.conf
%{_datadir}/glib-2.0/schemas/org.freedesktop.ColorHelper.gschema.xml
%{_datadir}/metainfo/org.freedesktop.colord.metainfo.xml
%{_datadir}/polkit-1/actions/org.freedesktop.color.policy
%{_mandir}/man1/*.1*

%{_libdir}/tmpfiles.d/colord.conf
%{_libdir}/udev/rules.d/*.rules

%{_libdir}/colord-plugins
%{_libdir}/colord-sensors

%{_unitdir}/colord.service
%{_sysusersdir}/colord-sysusers.conf

# session helper (pack always)
%{_libexecdir}/colord-session
%{_datadir}/dbus-1/interfaces/org.freedesktop.ColorHelper.xml
%{_datadir}/dbus-1/services/org.freedesktop.ColorHelper.service
%{_userunitdir}/colord-session.service


# RU: GUI/GTK (session helper).
# EN: GUI/GTK (session helper).
%if %{with gui}
%{_libexecdir}/colord-session
%{_datadir}/dbus-1/interfaces/org.freedesktop.ColorHelper.xml
%{_datadir}/dbus-1/services/org.freedesktop.ColorHelper.service
%{_userunitdir}/colord-session.service
%{_datadir}/bash-completion/completions/colormgr
%endif

# RU: SANE helper.
# EN: SANE helper.
%if 0%{?enable_sane}
%{_libexecdir}/colord-sane
%endif

# RU: Общие профили.
# EN: Common profiles.
%dir %{_datadir}/color/icc/colord
%{_datadir}/color/icc/colord/AdobeRGB1998.icc
%{_datadir}/color/icc/colord/ProPhotoRGB.icc
%{_datadir}/color/icc/colord/Rec709.icc
%{_datadir}/color/icc/colord/SMPTE-C-RGB.icc
%{_datadir}/color/icc/colord/sRGB.icc
%{_datadir}/color/icc/colord/Bluish.icc
%{_datadir}/color/icc/colord/x11-colors.icc

%files libs
%license COPYING
%{_libdir}/libcolord.so.2*
%{_libdir}/libcolordprivate.so.2*
%{_libdir}/libcolorhug.so.2*
%{_libdir}/girepository-1.0/*.typelib

%files extra-profiles
%{_datadir}/color/icc/colord/AppleRGB.icc
%{_datadir}/color/icc/colord/BestRGB.icc
%{_datadir}/color/icc/colord/BetaRGB.icc
%{_datadir}/color/icc/colord/BruceRGB.icc
%{_datadir}/color/icc/colord/CIE-RGB.icc
%{_datadir}/color/icc/colord/ColorMatchRGB.icc
%{_datadir}/color/icc/colord/Crayons.icc
%{_datadir}/color/icc/colord/DonRGB4.icc
%{_datadir}/color/icc/colord/ECI-RGBv1.icc
%{_datadir}/color/icc/colord/ECI-RGBv2.icc
%{_datadir}/color/icc/colord/EktaSpacePS5.icc
%{_datadir}/color/icc/colord/Gamma*.icc
%{_datadir}/color/icc/colord/NTSC-RGB.icc
%{_datadir}/color/icc/colord/PAL-RGB.icc
%{_datadir}/color/icc/colord/SwappedRedAndGreen.icc
%{_datadir}/color/icc/colord/WideGamutRGB.icc

%files devel
%{_includedir}/colord-1
%{_libdir}/libcolord.so
%{_libdir}/libcolordprivate.so
%{_libdir}/libcolorhug.so
%{_libdir}/pkgconfig/*.pc
%{_datadir}/gir-1.0/*.gir
%{_datadir}/vala/vapi/colord.vapi
%{_datadir}/vala/vapi/colord.deps

%files devel-docs
%dir %{_datadir}/gtk-doc/html/colord
%{_datadir}/gtk-doc/html/colord/*

%files tests
%dir %{_libexecdir}/installed-tests/colord
%{_libexecdir}/installed-tests/colord/*
%dir %{_datadir}/installed-tests/colord
%{_datadir}/installed-tests/colord/*

%changelog
* Wed Jan 21 2026 NiceOS Team <niceos@ncsgp.ru> - 1.4.8-1
- Первая сборка для НАЙС.ОС
