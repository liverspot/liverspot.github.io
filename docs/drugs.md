---
layout: page
title: Drugs
permalink: /drugs/
author: "Mark Fussell"
styles:
  - shiftRight1
---

<style>



/*================================== */
/*=== Topic-section in table styling */
/*================================== */

{% assign toc_table_style = "topics/drug_toc_table_style.txt" %}
{% include  {{toc_table_style}} %}

table tr:nth-child(1), /*Y*/
table tr:nth-child(1) /*Z*/
   {   
    color: #2e6da4;
    font-weight: bold;
    background-color: #deedf4;
  }

/*================================== */
/*=== Topic-Area Header Styling ===*/
/*================================== */



{% assign toc_header_style = "topics/drug_toc_header_style.txt" %}
{% include  {{toc_header_style}} %}

#zzz
{
    color: #2e6da4;
    font-weight: bold;
    background-color: #deedf4;
    width: 100%;
}

/*================================== */
/*================================== */
/*================================== */

</style>


The following entries are drugs that are used to treat conditions associated with pre-transplant and post-transplant organ diseases. Note that the entries may be under a brand name for pronounceability convenience.  The first alternate name in the table is always the generic version.   

There is a broader collection of information available at [Topics](/topics).

* *Index:*  &nbsp;&nbsp; [A-C](#a) &nbsp;•&nbsp; [D-F](#d) &nbsp;•&nbsp; [G-H](#g) &nbsp;•&nbsp; [I-L](#i) &nbsp;•&nbsp; [M-O](#m) &nbsp;•&nbsp; [P-S](#p) &nbsp;•&nbsp; [T-U](#t) &nbsp;•&nbsp; [V-Z](#v)
* *Entries:* &nbsp;&nbsp; [A&darr;](#acr) &nbsp;•&nbsp; [D&darr;](#deceased-organ-donation) &nbsp;•&nbsp; [G&darr;](#gabapentin) &nbsp;•&nbsp; [I&darr;](#icu) &nbsp;•&nbsp; [M&darr;](#medical-marijuana) &nbsp;•&nbsp; [P&darr;](#paracentesis) &nbsp;•&nbsp; [T&darr;](#tace) &nbsp;•&nbsp; [V&darr;](#valcyte)

## Index

{% assign toc_table = "topics/drug_toc_table.txt" %}
{% include  {{toc_table}} %}

## Entries

{% comment %}
====================================================================================
====================================================================================
====================================================================================
{% endcomment %}


{% assign content = "topics/drug_content.txt" %}
{% include  {{content}} %}
