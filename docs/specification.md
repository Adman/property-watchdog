# Property-Watchdog

## About

This is a project for monitoring newly published properties. Based on given URL, which contains list of
properties, the script will extract the information and details and build up the database. Newly published
properties will be sent to user.

## Technical details

* The project will be written in python and use flat structure (not the src one)
* It will use UV as a package and project manager
* For parsing HTML content it will use BeautifulSoup
* It will use JSON file as a database
* The project should support parsers for many property portals. For now we will implement parser only for nehnutelnosti.sk
* There should be a configuration file, which user needs to edit: Link to the listing of properties, email configuration (multiple emails allowed).


## Parser for nehnutelnosti.sk

* Example of listing: https://www.nehnutelnosti.sk/vysledky/2-izbove-byty/bratislava-ruzinov/predaj
* The parser should be able to read all pages (MuiPagination-ul class at the moment)
* Each property item contains some details
  * link to property detail
  * h2 with the title
  * paragraph p with address
  * paragraph p with number of rooms
  * paragraph p with square meters

## Format of email

Since the script will be executed periodically by 3rd party (cronjob), each email message may contain multiple newly
published properties. below you can find a pseudocode for email template:

```
Hello, newly published properties are:

{% for property in properties %}
   {{ index }}. {{ link to property }} title {{ endlink }} - {{ address }}, {{ number of rooms }}, {{ square meters }}, {{ price }} 
{% endfor %}
```

Note that aforementioned fields might be empty or null. In that case, send `?` as a placeholder for the affected field.

