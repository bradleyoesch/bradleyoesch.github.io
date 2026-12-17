#! /bin/sh -
PROGNAME=$0

ERROR="\033[0;31m"
WARN="\033[1;31m"
SUCCESS="\033[0;32m"
RESET="\033[0m"

echo "${CYAN}What's the title of the recipe?${RESET}"
read title

if [[ $title == "" ]]; then
    echo "${ERROR}Title is required, exiting${RESET}"
    exit 0
fi

title_lowercased=$(echo "$title" | awk '{print tolower($0)}')
dir="${title_lowercased// /-}"

file="recipes/$dir/index.md"

# if the recipe already exists, archive its index.md as index-yyyymmdd.md if replacing, otherwise exit
overwriting=false
if [[ -e "recipes/$dir" ]]; then

    archive="recipes/$dir/index-$(date +%Y%m%d).md"

    echo "Replace recipes/$dir? The current index.md will be saved as $archive (y/n [n])"
    read force

    [[ "$force" == "y" ]] && force=true || force=false

    if [[ $force == true ]]; then
        if [[ -e "$archive" ]]; then
            echo "${ERROR}$archive already exists, exiting${RESET}"
            exit 1
        fi
        echo "${WARN}Saving recipes/$dir/index.md as $archive${RESET}"
        mv "$file" "$archive"
        overwriting=true
    else
        echo "${ERROR}Exiting${RESET}"
        exit 0
    fi
fi

# make the directory, copy the template, replace the title
mkdir -p "recipes/$dir"
cp recipes/_bin/template.md $file
sed -i "" "s/TEMPLATE/$title/g" $file

# if we're overwriting, assume we've already done this and skip
if [[ $overwriting == false ]]; then
    # if the header already exists, add the line to the end
    # if it doesn't, add the header too
    if grep -Fxq "## Uncategorized" recipes/index.md
    then
        echo "- [$title](./$dir)" >> recipes/index.md
    else
        echo "
## Uncategorized

- [$title](./$dir)" >> recipes/index.md
    fi
fi

echo "${SUCCESS}Created recipe \"$title\"${RESET}"
echo "${SUCCESS}$file${RESET}"
