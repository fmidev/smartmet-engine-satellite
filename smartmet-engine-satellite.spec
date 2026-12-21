%define DIRNAME satellite
%define LIBNAME smartmet-%{DIRNAME}
%define SPECNAME smartmet-engine-%{DIRNAME}
Summary: SmartMet satellite engine
Name: %{SPECNAME}
Version: 26.12.21
Release: 1%{?dist}.fmi
License: MIT
Group: SmartMet/Engines
URL: https://github.com/fmidev/smartmet-engine-satellite
Source0: %{name}.tar.gz
BuildRoot: %{_tmppath}/%{name}-%{version}-%{release}-root-%(%{__id_u} -n)

# https://fedoraproject.org/wiki/Changes/Broken_RPATH_will_fail_rpmbuild
%global __brp_check_rpaths %{nil}

%if 0%{?rhel} && 0%{rhel} < 9
%define smartmet_boost boost169
%else
%define smartmet_boost boost
%endif

%define smartmet_fmt_min 12.0.0
%define smartmet_fmt_max 13.0.0
%define smartmet_fmt fmt-libs >= %{smartmet_fmt_min}, fmt-libs < %{smartmet_fmt_max}
%define smartmet_fmt_devel fmt-devel >= %{smartmet_fmt_min}, fmt-devel < %{smartmet_fmt_max}

BuildRequires: rpm-build
BuildRequires: gcc-c++
BuildRequires: make
BuildRequires: %{smartmet_boost}-devel
BuildRequires: smartmet-library-spine-devel >= 26.12.3
BuildRequires: smartmet-library-gis-devel >= 26.12.21-2
BuildRequires: smartmet-library-macgyver-devel >= 26.12.3
BuildRequires: smartmet-utils-devel >= 26.9.3
BuildRequires: libconfig17-devel
BuildRequires: %{smartmet_fmt_devel}
BuildRequires: gdal312-devel
#TestRequires: %{smartmet_boost}-devel
#TestRequires: smartmet-test-data >= 26.8.26
#TestRequires: smartmet-library-regression
Requires: %{smartmet_boost}-thread
Requires: %{smartmet_boost}-regex
Requires: smartmet-library-spine >= 26.12.3
Requires: smartmet-library-gis >= 26.12.21-2
Requires: smartmet-library-macgyver >= 26.12.3
Requires: libconfig17
Requires: %{smartmet_fmt}
Requires: gdal312-libs
Provides: %{SPECNAME}

%description
FMI SmartMet satellite engine serving precoloured satellite imagery
stored as cloud optimized GeoTIFF files.

%package -n %{SPECNAME}-devel
Summary: SmartMet %{SPECNAME} development headers
Group: SmartMet/Development
Provides: %{SPECNAME}-devel
Requires: %{SPECNAME} = %{version}-%{release}
Requires: smartmet-library-spine-devel >= 26.12.3
Requires: smartmet-library-macgyver-devel >= 26.12.3
Requires: %{smartmet_boost}-devel
%description -n %{SPECNAME}-devel
SmartMet %{SPECNAME} development headers.

%prep
rm -rf $RPM_BUILD_ROOT

%setup -q -n %{SPECNAME}

%build -q -n %{SPECNAME}
make %{_smp_mflags}

%install
%makeinstall

%clean
rm -rf $RPM_BUILD_ROOT

%files -n %{SPECNAME}
%defattr(0775,root,root,0775)
%{_datadir}/smartmet/engines/%{DIRNAME}.so
%defattr(0644,root,root,0755)
%dir %{_datadir}/smartmet/config-schema
%{_datadir}/smartmet/config-schema/engines.satellite.json

%files -n %{SPECNAME}-devel
%defattr(0664,root,root,0775)
%{_includedir}/smartmet/engines/%{DIRNAME}/*.h

%changelog
* Mon Dec 21 2026 Mika Heiskanen <mika.heiskanen@fmi.fi> - 26.12.21-1.fmi
- Register the GDAL drivers through Fmi::gdalRegisterAll(): concurrent GDALAllRegister() calls from parallel engine and plugin threads corrupted the heap
- Link with smartmet-library-gis for it

* Fri Dec 11 2026 Mika Heiskanen <mika.heiskanen@fmi.fi> - 26.12.11-1.fmi
- Removed redundant destructor declarations

* Tue Dec  8 2026 Andris Pavēnis <andris.pavenis@fmi.fi> 26.12.8-1.fmi
- Repackage

* Fri Dec 04 2026 Mika Heiskanen <mika.heiskanen@fmi.fi> - 26.12.4-1.fmi
- Added a schema of the configuration settings, installed as /usr/share/smartmet/config-schema/engines.satellite.json

* Thu Dec 3 2026 Mika Heiskanen <mika.heiskanen@fmi.fi> - 26.12.3-1.fmi
- Repackaged due to the ABI change of the date library in macgyver

* Wed Dec 02 2026 Mika Heiskanen <mika.heiskanen@fmi.fi> - 26.12.2-1.fmi
- The images of a directory are kept when its listing fails

* Mon Nov 30 2026 Mika Heiskanen <mika.heiskanen@fmi.fi> - 26.11.30-1.fmi
- GDAL error messages are now included in the exceptions thrown when a GDAL call fails

* Fri Nov 13 2026 Mika Heiskanen <mika.heiskanen@fmi.fi> - 26.11.13-1.fmi
- Include cleanup: headers include what they use and prefer forward declarations,
  unnecessary includes removed. No functional changes, but code using these headers may
  need to add includes it used to get indirectly

* Mon Oct 19 2026 Mika Heiskanen <mika.heiskanen@fmi.fi> - 26.10.17-2.fmi
- Repackaged: simultaneous CI runs corrupted the 26.10.17-1 RPMs
* Sat Oct 17 2026 Mika Heiskanen <mika.heiskanen@fmi.fi> - 26.10.17-1.fmi
- Wrap lines longer than 100 columns in the refactored code
- Split functions with a cognitive complexity above 25 into smaller helpers, no functional changes
- ABI change: new or changed members in installed headers, dependent packages must be rebuilt

* Fri Oct 16 2026 Mika Heiskanen <mika.heiskanen@fmi.fi> - 26.10.16-1.fmi
- Fixed compiler warnings and clang-tidy findings (unused code, unreachable code, empty statements, member initialization, parameter passing, noexcept), no functional changes

* Thu Oct 15 2026 Mika Heiskanen <mika.heiskanen@fmi.fi> - 26.10.15-1.fmi
- Fixed clang-tidy correctness findings (member initialization, rule of five, printf formats, dead stores)
- Requires 26.10.15 versions of spine due to their ABI changes

* Sat Oct 03 2026 Mika Heiskanen <mika.heiskanen@fmi.fi> - 26.10.3-1.fmi
- Remove unnecessary copies found by clang-tidy performance checks

* Thu Sep 24 2026 Mika Heiskanen <mika.heiskanen@fmi.fi> - 26.9.24-1.fmi
- Wait until an image file has not been modified for min_file_age_secs (default 30) before reading it, since some images are written in place
- Retry a file which failed to read once it has changed, instead of skipping it for good

* Wed Sep 23 2026 Mika Heiskanen <mika.heiskanen@fmi.fi> - 26.9.23-1.fmi
- Repackaged due to base library ABI changes

* Tue Sep 15 2026 Mika Heiskanen <mika.heiskanen@fmi.fi> 26.9.15-5.fmi
- The new statistics virtuals moved to the end of the API class so that the slots of find and warp are unchanged from 26.9.1
* Tue Sep 15 2026 Mika Heiskanen <mika.heiskanen@fmi.fi> 26.9.15-4.fmi
- Reuse the CRS of the newest image of the product when a file shares its grid, six times less CPU per file
* Tue Sep 15 2026 Mika Heiskanen <mika.heiskanen@fmi.fi> 26.9.15-3.fmi
- The first scan reads image metadata with 'maxthreads' threads from one queue, newest first
- The bounding box estimate is cached per grid so that the PROJ mutex does not serialize the reads
- The warnings and the first scan report carry a timestamp like the other engines
* Tue Sep 15 2026 Mika Heiskanen <mika.heiskanen@fmi.fi> 26.9.15-2.fmi
- Poll the directories by their modification time and list them only when it changes
- List file names only, one listing per directory instead of one per product
- A missing directory is polled and picked up when it appears
- The first scan runs the directories in parallel and reports its duration
* Tue Sep 15 2026 Mika Heiskanen <mika.heiskanen@fmi.fi> 26.9.15-1.fmi
- Read the metadata of the newest max_files images only, the rest were read and discarded
- Open images without listing the directory for sidecar files, which dominated the cost on NFS
- Engine::imagesRead() counts the files opened by the scanner
* Tue Sep  1 2026 Andris Pavenis <andris.pavenis@fmi.fi> 26.9.1-1.fmi
- Engine.h now holds the API only and the work moved to EngineImpl
- Added support for disabling the engine with 'disabled = true;'
- Only the headers of the API are installed
* Mon Aug 31 2026 Mika Heiskanen <mika.heiskanen@fmi.fi> 26.8.31-1.fmi
- An empty configuration is now legal: a warning is printed and the listings are empty
* Wed Aug 26 2026 Mika Heiskanen <mika.heiskanen@fmi.fi> 26.8.26-5.fmi
- The warp result reports which overview level the pixels came from
* Wed Aug 26 2026 Mika Heiskanen <mika.heiskanen@fmi.fi> 26.8.26-4.fmi
- Tests use the images of the smartmet-test-data package
- Silenced the PROJ reports about points which are not on the Earth
* Wed Aug 26 2026 Mika Heiskanen <mika.heiskanen@fmi.fi> 26.8.26-3.fmi
- Added warpValues for products which hold values instead of colours
* Wed Aug 26 2026 Mika Heiskanen <mika.heiskanen@fmi.fi> 26.8.26-2.fmi
- Products are now identified by a producer and a parameter
* Wed Aug 26 2026 Mika Heiskanen <mika.heiskanen@fmi.fi> 26.8.26-1.fmi
- Initial release: satellite imagery engine for the WMS plugin
