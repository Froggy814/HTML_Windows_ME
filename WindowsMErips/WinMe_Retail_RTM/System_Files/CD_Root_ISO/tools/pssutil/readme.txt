	---------------------------------------------------------------------
README for Microsoft Windows 9X and Windows 2000 HCT for ACPI Systems
	               Evaluating PC BIOS ACPI Implementation
 	                           June 2000	                   
	----------------------------------------------------------------------

	             (c) Copyright Microsoft Corporation, 2000


------------------------
HOW TO USE THIS DOCUMENT
------------------------
To view this document onscreen in Notepad, maximize the Notepad window.

To print this document, open it in Notepad, click the File menu, and
then click Print.


This package contains the Advanced Configuration and Power Interface 
(ACPI) Hardware Compatibility Test (HCT) suite for Microsoft Windows 98 
and higher, and Windows 2000. It is intended to verify system hardware and firmware 
(BIOS) compliance with the ACPI (v1.0b) specification, and PC 99 Guidelines.

--------
CONTENTS
--------

OVERVIEW
REQUIREMENTS
INSTALLATION
USAGE
ADDITIONAL TOOLS AND RESOURCES
HELP / ISSUES
REFERENCE DOCUMENTS


Windows 98 HCT for ACPI Systems
Version 1.61

Overview
========

The purpose of the following Hardware Compatibility Test (HCT) is to 
help verify your system's BIOS for ACPI compatibility.  This test is 
similar to the one run by WHQL, but successful completion of this 
test does not guarantee WHQL certification.  For more information 
about WHQL certification, go to:
http://microsoft.com/hwdev/onnow/

This test will provide you with information about the compatibility 
of your ACPI BIOS with the ACPI Specification.  

The install program (ACPIHCTv1.61.exe) will create a directory named
C:\ACPIHCT and will install the following HCT tool set:

* ACPIHCT.exe - Verifies your ACPI table's namespace. 


Requirements
============

This test runs on Windows 9X and Windows 2000 that is in ACPI mode. 

There are two methods to install your system in ACPI mode on Windows 9X.  
The easiest method is to run Windows 9X Setup again, using the switch
/P J (type SETUP /P J).  If your system has a valid ACPI BIOS, Windows 
will be installed in ACPI mode.  

The other method involves modifying the registry and copying the Windows 
CAB files locally.  For more information about installing your system in 
ACPI mode by using this method, go to:
http://www.microsoft.com/hwdev/desinit/retailup.HTM

For Windows 2000, go to:
http://www.microsoft.com/hwdev/onnow/ACPI_lists.htm#How to learn how to install ACPI on Windows 2000 

   Note 
   * This HCT will not install on a system that is not running in ACPI mode.    
	

Installation
============

You can install the ACPI HCT by running the ACPIHCTv1.61.exe file.  
It creates a directory named C:\ACPIHCT and places ACPIHCT.EXE in that directory. 


Usage
=====

Double-click ACPIHCT.EXE; it will automatically run the tests, create 
ACPIHCT.TXT in the C:\ACPIHCT directory, and open ACPIHCT.TXT for you to view 
the results. If an error is found in the log, please consult the latest ACPI 
Specification at: http://www.teleport.com/~acpi or the online version at:
http://www.teleport.com/~acpi/acpihtml/home.htm as a reference on how to 
address the problem.


Additional Tools and Resources
==============================

For additional tools to help test your ACPI system, go to:
http://www.microsoft.com/hwdev/onnow.

Links to the latest specifications, white papers, resources, and more can 
be found from this site.  


Help/Issues
===========

For help or for issues you may have using this tool, send e-mail to:
winpower@hwdev.org  


Reference Documents
===================

ACPI Specification v 1.0b 
* http://www.teleport.com/~acpi
* http://www.teleport.com/~acpi/acpihtml/home.htm

PCI Specification 2.1
* http://www.pcisig.com/

PC 99 System Design Guide
* http://microsoft.com/hwdev/pc99.htm
* ISBN 0-7356-0518-1

