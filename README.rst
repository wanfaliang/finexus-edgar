sec-edgar
=========

|Tests Status| |Docs Status|

.. note::
   This is a fork of the original `sec-edgar <https://github.com/sec-edgar/sec-edgar>`_
   project by Rahul Ranjan and Jack Moody, licensed under Apache License 2.0.

Custom Additions
----------------

This fork includes the following enhancements:

* **Configuration Management**: `.env` file support for easy configuration
* **Config Module**: `config.py` for centralized settings management
* **Example Scripts**: Pre-built examples demonstrating common use cases
* **Setup Guide**: Detailed `SETUP.md` with installation and usage instructions

For setup instructions, see `SETUP.md <SETUP.md>`_.

About
-----

Getting filings of various companies at once is really a pain, but
SEC-Edgar does that for you. You can download all of a company's
periodic reports, filings and forms from the EDGAR database with a
single command.

Installation
------------

**For this fork:**

.. code:: bash

   # Clone this repository
   $ git clone https://github.com/YOUR_USERNAME/sec-edgar.git
   $ cd sec-edgar

   # Install in development mode
   $ pip install -e .

   # Configure your settings
   $ cp .env.example .env
   # Edit .env with your name and email

**For the original package:**

.. code:: bash

   $ pip install secedgar

Running
-------

If you are using Jupyter Notebook, you'll need to install and configure nest-asyncio:

.. code-block:: bash

   pip install nest-asyncio

Then add the following code at the start of your notebook:

.. code-block:: python

   import nest_asyncio
   nest_asyncio.apply()

Using Configuration (This Fork)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

**Command-Line Tool (Recommended):**

.. code:: bash

    # Download Apple 10-K filings
    python download_filings.py --tickers aapl --type 10-K --count 5

    # Multiple companies
    python download_filings.py --tickers aapl msft googl --type 10-Q --count 2

    # See all options
    python download_filings.py --help

**Python Code:**

.. code:: python

    from secedgar import filings, FilingType
    from config import get_user_agent, get_download_dir

    # Settings loaded from .env file
    my_filings = filings(cik_lookup="aapl",
                         filing_type=FilingType.FILING_10Q,
                         user_agent=get_user_agent())
    my_filings.save(str(get_download_dir()))

**Examples:**

.. code:: bash

    python download_and_parse.py  # Run built-in examples
    python explore_filings.py     # Interactive file browser

Company Filings
~~~~~~~~~~~~~~~

Single Company
^^^^^^^^^^^^^^

.. code:: python

    from secedgar import filings, FilingType

    # 10Q filings for Apple (ticker "aapl")
    my_filings = filings(cik_lookup="aapl",
                         filing_type=FilingType.FILING_10Q,
                         user_agent="Your name (your email)")
    my_filings.save('/path/to/dir')


Multiple Companies
^^^^^^^^^^^^^^^^^^

.. code:: python

    from secedgar import filings, FilingType

    # 10Q filings for Apple and Facebook (tickers "aapl" and "fb")
    my_filings = filings(cik_lookup=["aapl", "fb"],
                         filing_type=FilingType.FILING_10Q,
                         user_agent="Your name (your email)")
    my_filings.save('/path/to/dir')


Daily Filings
~~~~~~~~~~~~~


.. code:: python

    from secedgar import filings
    from datetime import date

    daily_filings = filings(start_date=date(2021, 6, 30),
                            user_agent="Your name (your email)")
    daily_urls = daily_filings.get_urls()



Supported Methods
-----------------

Currently this crawler supports many different filing types. To see the full list, please refer to the docs. If you don't see a filing type you would like
to be supported, please create an issue on GitHub.

Documentation
--------------
To learn more about the APIs and latest changes in the project, read the `official documentation <https://sec-edgar.github.io/sec-edgar>`_.

License and Credits
-------------------

This project is licensed under the **Apache License 2.0** - see the `LICENSE <LICENSE>`_ file for details.

**Original Project:**

* Original repository: `sec-edgar/sec-edgar <https://github.com/sec-edgar/sec-edgar>`_
* Author: Rahul Ranjan
* Maintainer: Jack Moody

**This Fork:**

* Custom configuration and example scripts
* Enhanced setup documentation

Contributing
------------

To contribute to the original project, visit the `upstream repository <https://github.com/sec-edgar/sec-edgar>`_.

For issues specific to this fork, please open an issue in this repository.


.. |Tests Status| image:: https://github.com/sec-edgar/sec-edgar/actions/workflows/test.yml/badge.svg
   :target: https://github.com/sec-edgar/sec-edgar/actions/workflows/test.yml
.. |Docs Status| image:: https://github.com/sec-edgar/sec-edgar/actions/workflows/docs.yml/badge.svg
   :target: https://github.com/sec-edgar/sec-edgar/actions/workflows/docs.yml
