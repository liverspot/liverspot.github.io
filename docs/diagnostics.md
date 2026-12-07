---
layout: page
title: Diagnostics
permalink: /diagnostics/
author: "Mark Fussell"
styles:
  - shiftRight1
---

<style>



/*================================== */
/*=== Topic-section in table styling */
/*================================== */

{% assign toc_table_style = "topics/diagnostic_toc_table_style.txt" %}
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



{% assign toc_header_style = "topics/diagnostic_toc_header_style.txt" %}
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


The following entries are diagnostics (procedures and tests) that are used to better understand conditions associated with pre-transplant and post-transplant organ diseases. 

There are also subcollections specifically for [Anatomies](/anatomies), [Conditions](/conditions), [Diagnostics](/diagnostics), [Drugs](/drugs), [Finances](/finances), [Transplants](/transplants), [Treatments](/treatments), and [Other](/others) topics from the [Full List](/topics).

* *Index:*  &nbsp;&nbsp; [A-C](#a) &nbsp;•&nbsp; [D-F](#d) &nbsp;•&nbsp; [G-H](#g) &nbsp;•&nbsp; [I-L](#i) &nbsp;•&nbsp; [M-O](#m) &nbsp;•&nbsp; [P-S](#p) &nbsp;•&nbsp; [T-U](#t) &nbsp;•&nbsp; [V-Z](#v)

## Index

{% assign toc_table = "topics/diagnostic_toc_table.txt" %}
{% include  {{toc_table}} %}

## Entries

{% comment %}
====================================================================================
====================================================================================
====================================================================================
{% endcomment %}


{% assign content = "topics/diagnostic_content.txt" %}
{% include  {{content}} %}
