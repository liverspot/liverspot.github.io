#!/usr/bin/env python
"""\
Process the topics.md file to find citations and hook them to the known sources.

Directly modifies the 'docs/topics.md' file although it creates a backup.  Could change this
to using a '.local' version of those files when working with the script, or to take them in as a parameter.
But given the directory is under 'git' management, wiping the file isn't particularly problematic.

Also regenerates and rewrites the 'docs/_data/citations.yml' file, but that is a derived file and all content
is sourced from the 'topics.md' file.

It expects the file paths to be from the 'home' directory.  Also the 'sources' array is manually synchronized
with the '_sources' directory.

Usage: python src/processTopicCitations.py
"""

import fileinput
import re
import sys
from urllib.parse import urlsplit
import frontmatter
import os
import json

# Current collection of sources: derived from '_sources' directory metadata information
sources = {}

# Current collection of topics: derived from '_topics' directory metadata information
topics = {}
topic_entries = {}

# Filepaths relative to the 'home' directory of the project
# Expecting the script to be called from there.
topics_file_filepath = "./docs/topics.md"
citation_filepath = "./docs/_data/citations.yml"
sources_filepath = "./docs/_sources"
topics_filepath = "./docs/_topics"
topics_lists_includes_filepath = "./docs/_includes/topics"
topics_entries_includes_filepath = "./docs/_includes/topics_entries"


# Identify citation lines by the pattern:
# * [#] … <url>
pattern1_citation = r"\*\s+\[(\d+)\]([^\<]+)<([^\>]+)>"
# pattern1a_citation = r"\*\s+\[(\d+)\]([^\<]+)<([^\>]+)>"

# Break apart the '…' if it matches
# … «citation-description» …
pattern1b_citationtext = r"([^«]*)«([^»]+)»(.*)"

# Identify Topic lines by the pattern:
# ### Topic-Name
pattern2_subsection3 = r"\#\#\# (.*)"

# Break apart Topic-Name if it matches
# [Topic-Name](link)
pattern2b_topiclink = r"\[([^\[]*)\]\(([^\)]*)\)"

#* _Alternate Names:_
#* _Generic:_ Tacrolimus

pattern3_keywordbullet = r"\*\s+\_([^\_]+)\_\s*"

# Sources found for documentation
found_sources = {}
found_topics = {}
found_drugs = {}
found_categories = {}
found_relationships = {}

category_key_map = {
    'anatomy' : 'anatomies'
}

def make_anchor_name(name: str) -> str:
    # 1. Convert to lowercase and strip leading/trailing whitespace
    slug = name.lower().strip()

    # 2. Replace all spaces with hyphens
    slug = slug.replace(' ', '-')

    # 3. Remove any non-alphanumeric characters (excluding hyphens)
    slug = ''.join(c for c in slug if c.isalnum() or c == '-')

    # 4. Remove consecutive hyphens
    while '--' in slug:
        slug = slug.replace('--', '-')

    return slug


extracted_data = []

for filename in os.listdir(sources_filepath):
    if filename.endswith('.md'):
        identifer_length = len(filename)-3
        identifier = filename[0:identifer_length]
        file_path = os.path.join(sources_filepath, filename)

        # Parse front matter and content
        with open(file_path, 'r', encoding='utf-8') as f:
            post = frontmatter.load(f)

            # Fetch all front matter attributes as a dictionary
            metadata = post.metadata
            metadata['filename'] = filename
            metadata['identifier'] = identifier
            # Optional: capture the markdown body text as well
            # metadata['content_body'] = post.content

            extracted_data.append(metadata)

for entry in extracted_data:
    # print(entry['identifier'], entry['name'], file=sys.stderr)
    sources[entry['identifier']]=entry['short-name']

extracted_data = []

for filename in os.listdir(topics_filepath):
    if filename.endswith('.md'):
        identifer_length = len(filename)-3
        identifier = filename[0:identifer_length]
        file_path = os.path.join(topics_filepath, filename)

        # Parse front matter and content
        with open(file_path, 'r', encoding='utf-8') as f:
            post = frontmatter.load(f)

            # Fetch all front matter attributes as a dictionary
            metadata = post.metadata
            metadata['filename'] = filename
            metadata['identifier'] = identifier
            # Optional: capture the markdown body text as well
            # metadata['content_body'] = post.content

            extracted_data.append(metadata)

for entry in extracted_data:
    print(entry['identifier'], entry['name'], file=sys.stderr)
    topics[entry['identifier']]=entry['name']

# print(f"Found {len(sources.keys())} registered sources\n",  file=sys.stderr)

with open(citation_filepath, "w", encoding="utf-8") as citations_file:

    # This moves the original 'topics_filepath' to a '.bak' version, and writes a new version of 'topics_filepath'
    # with fileinput.input(files=topics_file_filepath, inplace=True, backup=".bak") as main_file:
    with open(topics_file_filepath, "r", encoding="utf-8") as main_file:
        # Loop over all the lines in the file
        subsection3 = ""
        subsection3_count = 0
        subsection3_text = ""
        precontent_text = ""


        for line in main_file:
            if line.strip() == '<!-- Content -->':
                print("Found Content:", line, file=sys.stderr)
                ### Save the pre-content text
                ### Change to normal mode


            # Check for subsection match
            match2 = re.match(pattern2_subsection3, line)
            if match2:
                # New subsection — save old one if it exists
                if subsection3:
                    old_subsection = found_topics[subsection3]
                    old_subsection['text']=subsection3_text
                    if 'category' not in old_subsection:
                        found_categories.setdefault('other', []).extend([subsection3])

                # print("Saving Subsection:", found_topics[subsection3], file=sys.stderr)

                subsection3 = match2.group(1)
                subsection3_count += 1
                subsection3_text = ""

                # found_topics[subsection3]={}
                subsection3_url = ""
                match2b = re.match(pattern2b_topiclink, subsection3)
                if match2b:
                    subsection3, subsection3_url = match2b.groups()

                subsection3_slug = make_anchor_name(subsection3)
                if not subsection3_url:
                    subsection3_url = "#"+subsection3_slug

                # print(f"### [{subsection3}]({subsection3_url})", file=main_file)

                subsection3_prefix = subsection3[0].lower()

                topics_entry = topics.get(subsection3_slug)
                found_topics[subsection3]= {'key': subsection3, 'slug': subsection3_slug,'count': subsection3_count, 'prefix': subsection3_prefix, 'entry': topics_entry}
                found_categories.setdefault('topic', []).extend([subsection3])

                # topics[entry['identifier']]=entry['name']

                print("Found Subsection:", found_topics[subsection3], file=sys.stderr)
                continue

            if subsection3 == "":
                precontent_text += line;
                continue

            # Check for additional information
            match3 = re.match(pattern3_keywordbullet, line)
            if match3:
                keyword = make_anchor_name(match3.group(1))
                text_after : str = line[match3.end():]
                print("   * Found KeywordBullet Info:", subsection3, keyword, text_after,  file=sys.stderr)

                topic_entry = found_topics[subsection3]
                topic_entry[keyword]=text_after.strip()


                text_after_split = [item.strip() for item in text_after.split(",")]
                if keyword == "brand":
                    print("   * Found Brand Info:", subsection3, keyword, text_after_split,  file=sys.stderr)
                if keyword == "generic":
                    print("   * Found Generic Info:", subsection3, keyword, text_after_split,  file=sys.stderr)
                    # found_categories.setdefault('drug', []).extend([subsection3])
                if keyword == "related-to":
                    print("   * Found Related To:", subsection3, keyword, text_after_split,  file=sys.stderr)
                    topic = found_topics[subsection3]
                    slug = topic['slug']
                    topic_ref_keys = []
                    topic_ref_text = ""
                    #print(f"### [{subsection3}]({subsection3_url})", file=main_file)

                    topic_count = 1
                    for topic_ref in text_after_split:
                        match2b = re.match(pattern2b_topiclink, topic_ref)
                        if match2b:
                            topic_ref, topic_ref_url = match2b.groups()
                        topic_ref_key = make_anchor_name(topic_ref)
                        topic_ref_keys.extend([topic_ref])
                        found_relationships.setdefault(topic_ref_key, []).extend([subsection3])
                        if topic_ref_text:
                            topic_ref_text += ", "
                        a_code_point = 0x24D0
                        topic_count_letter = chr(a_code_point + topic_count - 1)
                        topic_ref_text += f"[{topic_ref}](/topics#{topic_ref_key})<sub>{topic_count_letter}</sub>  " #{topic_count_letter}
                        topic_count += 1

                    topic['related-to']=topic_ref_text
                    # Rewrite line

                    line = "* _Related To:_ "+topic_ref_text+"\n"

                if keyword == "category":
                    print("   * Found Category Info:", subsection3, keyword, text_after_split,  file=sys.stderr)
                    topic = found_topics[subsection3]
                    slug = topic['slug']
                    categories_keys = []
                    categories_text = ""
                    #print(f"### [{subsection3}]({subsection3_url})", file=main_file)

                    for category in text_after_split:
                        match2b = re.match(pattern2b_topiclink, category)
                        if match2b:
                            category, category_url = match2b.groups()
                        category_key = category.lower()
                        if category_key == '∀':
                            continue
                        categories_keys.extend([category])
                        found_categories.setdefault(category_key, []).extend([subsection3])
                        if categories_text:
                            categories_text += ", "
                        category_page = category_key_map.get(category_key, category_key+"s")
                        categories_text += f"[{category_key.title()}](/{category_page}#{slug})"

                    topic['category']=categories_keys
                    # Rewrite line


                    line = "* _Category:_ "+categories_text+f", [∀](/topics#{slug})\n"   #\*\s+\_([^\_]+)\_\s*

                if keyword == "topic-page":
                    print("   * Found Topic-Page Info:", subsection3, keyword, text_after.strip(),  file=sys.stderr)
                    # //Skipping from line update

                if keyword == "mentioned-by":
                    # Skip because it is generated
                    continue

                subsection3_text += line

                #print(line, end="", file=main_file)
                continue

            # Check for citation match
            match1 = re.match(pattern1_citation, line)
            if match1:
                number, text, url = match1.groups()
                parsed_url = urlsplit(url)

                hostname = parsed_url.hostname
                hostname_parts = hostname.split(".")

                # Match exactly as possible
                source_tag = "".join(hostname_parts)
                for start in range(0,len(hostname_parts)-1): #0-based indexing
                    test_tag = "".join(hostname_parts[start:])
                    if test_tag in sources:
                        source_tag = test_tag
                        break #Found the tag in sources

                # print("Found:", source_tag, file=sys.stderr)


                # source_tag = ""
                # while ()
                # source_tag = "".join(hostname_parts[-2:])
                # if source_tag.startswith("org"):
                #     source_tag = "".join(hostname_parts[-3:])
                # if source_tag.startswith("co"):
                #     source_tag = "".join(hostname_parts[-3:])

                # Check for a description within the line (anywhere in line, although it should be in the text section)
                match1b = re.match(pattern1b_citationtext, line)
                if match1b:
                    prefix, description, suffix = match1b.groups()
                    if description:
                        description = f"«{description}» "
                        # print(source_tag, url, description, file=sys.stderr)
                else:
                    description = ""

                if source_tag in found_sources:
                    found_sources[source_tag]["count"] = found_sources[source_tag]["count"]+1
                else:
                    found_sources[source_tag] = {"count": 1}

                # Output the citation information to the 'citations_file' if the source is in our list of mappings
                if source_tag in sources:
                    source_entry = sources[source_tag]
                    citations_file.write(f"- url: {url}\n")
                    citations_file.write(f"  source: {source_tag}\n")
                    citations_file.write(f"  topic-name: {subsection3}\n")
                    citations_file.write(f"  topic-slug: {subsection3_slug}\n")
                    citations_file.write(f"  path: /topics/#{subsection3_slug}\n")
                    citations_file.write(f"  description: \"{description}\"\n")

                    # Augment the citation with a source reference
                    source_text = f" [{source_entry}](/source/{source_tag}/) {description}— "
                else:
                    # Otherwise, the source_text is just the original text [untouched]
                    source_text = text

                subsection3_text += f"* [{number}]{source_text}<{url}>\n"
                # print(f"* [{number}]{source_text}<{url}>", file=main_file)
                continue

            subsection3_text += line
            # print(line, file=main_file, end="")

# Finish up last entry

found_topics[subsection3]['text']=subsection3_text

# Informational output to look for new entries to add to '_sources'
print(f"Processed citations from {len(found_sources.keys())} sources out of {len(sources.keys())} registered sources\n",  file=sys.stderr)

any_unregistered = False
for key, value in found_sources.items():
    if key not in sources:
        if value["count"] > 1:
            if not any_unregistered:
                print("The following are currently unregistered sources with more than 1 citation:",  file=sys.stderr)
            any_unregistered = True

            print(f"{key}: {value}",  file=sys.stderr)


relevant_keys = ['generic','brand','alternate-names']
current_prefix = ''
current_count = ''


table_header = """| Topic                                                                              | Alternate Name                                |
|------------------------------------------------------------------------------------|-----------------------------------------------|"""


content_spacer = """"""


# found_categories.setdefault(keyword, []).extend([subsection3])
for key in sorted(found_categories):
    outfile_table_name = f"{topics_lists_includes_filepath}/{key}_toc_table.txt"
    outfile_table_style_name = f"{topics_lists_includes_filepath}/{key}_toc_table_style.txt"
    outfile_header_style_name = f"{topics_lists_includes_filepath}/{key}_toc_header_style.txt"
    outfile_content_name = f"{topics_lists_includes_filepath}/{key}_content.txt"
    print(f"Category: {outfile_content_name}",  file=sys.stderr)

    current_prefix = ''
    key_count = 0

    ## Check if we are in the main 'topic' entry and then write out to 'file' as well
    with open(outfile_table_name, "w", encoding="utf-8") as outfile_table_file, \
            open(outfile_table_style_name, "w", encoding="utf-8") as outfile_table_style_file, \
            open(outfile_header_style_name, "w", encoding="utf-8") as outfile_header_style_file, \
            open(outfile_content_name, "w", encoding="utf-8") as outfile_content_file:
        print(table_header,  file=outfile_table_file)

        for subsection in found_categories[key]:
            value = found_topics[subsection]

            print(f"Entry: {key}#{key_count} • {subsection}: {value} ",  file=sys.stderr)
            key_count += 1


            #     result = " ".join(value.values())original.keys() & target_keys
            relevant_values = [value[k] for k in relevant_keys if k in value]
            # print(f"{key}: {"; ".join(relevant_values)}",  file=sys.stderr)
            subsection3_prefix = value['prefix']
            subsection3_count = value['count']
            subsection3_slug = value['slug']
            subsection3_key = value['key']
            subsection3_entry = value['entry']

            # print(f"{key}: {value} • {subsection3_prefix} • {"; ".join(relevant_values)}",  file=sys.stderr)
            if current_prefix != subsection3_prefix:
                current_prefix = subsection3_prefix
                current_count = key_count
                current_slug = subsection3_slug
                print(f"table tr:nth-child({current_count}), /*{current_prefix}*/",  file=outfile_table_style_file)
                print(f"#{current_slug}, ",  file=outfile_header_style_file)
                print(f"|[{subsection3_key} &darr;](#{subsection3_slug}) <a id=\"{subsection3_prefix}\"></a>|{"; ".join(relevant_values)}|",  file=outfile_table_file)
            else:
                print(f"|[{subsection3_key} &darr;](#{subsection3_slug})|{"; ".join(relevant_values)}|",  file=outfile_table_file)

            subsection3_text = value['text'].rstrip("\r\n")
            subsection3_text_out = ""
            for line_num, line in enumerate(subsection3_text.splitlines(), start=1):
                match3 = re.match(pattern3_keywordbullet, line)
                if match3:
                    keyword = make_anchor_name(match3.group(1))
                    text_after : str = line[match3.end():]
                    if keyword == 'category':
                        print("   * Transform Found KeywordBullet Info:", subsection3, keyword, text_after,  file=sys.stderr)
                        ### Look for any references
                        if subsection3_slug in found_relationships:
                            relationships = found_relationships[subsection3_slug]
                            print("   * Transform Found Relationship:", found_relationships[subsection3_slug],  file=sys.stderr)
                            relationship_ref_text = ""
                            for relationship in relationships:
                                relationship_ref_key = make_anchor_name(relationship)
                                if relationship_ref_text:
                                    relationship_ref_text += ", "
                                relationship_ref_text += f"[{relationship}](/topics#{relationship_ref_key})"
                            subsection3_text_out += "* _Mentioned By:_ "+relationship_ref_text+"\n"
                        subsection3_text_out += line+"\n"
                    else:
                        subsection3_text_out += line+"\n"
                else:
                    subsection3_text_out += line+"\n"

            print(content_spacer, file=outfile_content_file)
            print(f"### [{subsection3_key}](#{subsection3_slug})",  file=outfile_content_file)
            # print(f"<h3>{subsection3_key}</h3>", file=outfile_drug_content_file)
            print(subsection3_text_out, file=outfile_content_file)

            if 'topic-page' in value:
                print(f"TopicPage: {key}#{key_count} • {subsection}:  {subsection3_slug} ",  file=sys.stderr)
                outfile_entry = f"{topics_entries_includes_filepath}/{subsection3_slug}__entry.txt"
                with open(outfile_entry, "w", encoding="utf-8") as outfile_entry_file:
                    print(subsection3_text_out,  file=outfile_entry_file)


## Rewrite the source file
topic_content_filepath=f"{topics_lists_includes_filepath}/topic_content.txt"
with open(topic_content_filepath, "r", encoding="utf-8") as file:
    topic_content = file.read()

with open(topics_file_filepath, "w", encoding="utf-8") as main_file:
    print(precontent_text.rstrip("\r\n"), file=main_file)
    print(topic_content, file=main_file)
