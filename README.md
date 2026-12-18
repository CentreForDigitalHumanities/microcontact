Microcontact
============
**Microcontact. Language Variation and Change from the Italian heritage perspective** is an ERC-funded research project that aims to understand language change from a syntactic microvariational perspective, by observing core syntactic aspects of Romance languages in contact. More information can be found [here](https://microcontact.sites.uu.nl/project/).

Configuration
-------------
Shared settings used across all environments live in `microcontact.settings_common`. Local development defaults (such as SQLite, `DEBUG = True`, `.tmp` static files, and console debug logging) are defined in `microcontact.settings`. See the "Database" section below for comments on the `DATABASES` setting in particular.

For local development use, create a Python module in the project root that starts with `from microcontact.settings import *` and then selectively override settings. Your file will be automatically ignored by git if you call it `config.py`.

For production use, create a separate Python settings module elsewhere in the filesystem under restrictive access rights that starts with `from microcontact.settings_common import *`, and configure the environment-specific settings (`SECRET_KEY`, `ALLOWED_HOSTS`, `DATABASES`, `GMAPIKEY`, `STATIC_ROOT`, `MEDIA_ROOT`, etc.).

In either case, set the environment variable `DJANGO_SETTINGS_MODULE` to the module name of your customized settings in order to use it. Depending on location of your settings module, you may also need to set `PYTHONPATH`. For documentation, see the [Django documentation on settings][1].

Google Maps API key
-------------------
You need to obtain an API key for Google Maps in order for the frontend application to work. Save the key (with nothing else) in a file named `.gmapikey` in the project root directory. This file is ignored by Git.

Dependencies
------------

The needed dependencies on Debian trixie are `libmagic1t64 ffmpeg` for audio processing.

Create and activate a Python 3.14 virtual environment, then run `python -m pip install -r requirements.txt`.

For the JavaScript dependencies, install Node.js and npm, then run `npm ci`. For local development, also run `npx bower install` to install all frontend dependencies. For deployment, `npm run dist` installs production Bower dependencies and builds the optimized assets automatically.

For audio conversion, get ffmpeg. See instructions for Windows, OS X and Ubuntu [here][21].

For file type detection we use the [python-magic][22] package, which depends on `libmagic` being installed on your system.

Database
--------
The default configuration in `microcontact.settings` assumes a SQLite database.
SQLite and PostgreSQL are also the only database backends supported by the `requirements.txt`.
The Compose setup uses PostgreSQL 19.
If you choose a different backend, you will need to install additional libraries.
For most backends, including PostgreSQL, you will also need to create a dedicated database and a dedicated user with all privileges on that database.
For local development, the database user should also be able to create new databases in order to enable testing.
See the [Django settings reference][2] for instructions on setting `DATABASES`.

In order to bootstrap your local database before first running the application, run `python manage.py migrate`. Run this command again after defining new migrations. In order to define a new migration (after modifying the database schema), run `python manage.py makemigrations` and edit the generated file. See the [Django documentation on migrations][14] for details.

Local development
-----------------
Make sure that your virtual environment is activated, then run `grunt`. This will do many things:

  - Compile the CoffeeScript, Sass and Mustache sources to browser-ready static assets (these are hidden in `/.tmp` under the project root).
  - Run all unit tests once (this relies on you having installed `pytest`).
  - Run the Django-based development server on `localhost:8000/`.
  - Watch all sources for changes, automatically recompiling static assets, re-running unit tests and reloading any open browser tabs where applicable.

All subprocesses log to the same single terminal that you run `grunt` from, so the output will be a mess at first. After that, however, you will be grateful for the combined output, as any server hiccups, test failures and compilation errors will automatically come to your attention from a single window. This process keeps running until you kill it with `ctrl-c`.

At your option, you may also run any of the tasks above separately. The required commands are listed below with pointers to further documentation. Refer to the `Gruntfile.coffee` for the definitions and configuration of the Grunt-based tasks.

  - `grunt handlebars` to precompile all Mustache templates except for the `index.mustache` to a single `templates.js` ([grunt-contrib-handlebars][13]).
  - `grunt coffee` to compile all CoffeeScript sources to JavaScript ([grunt-contrib-coffee][3]).
  - `grunt clean:develop compile-handlebars:develop` to generate the `index.html` ([grunt-compile-handlebars][4]). The `clean` step is necessary because `compile-handlebars` appends to output files instead of replacing them.
  - `grunt sass postcss` to compile the stylesheets from Sass to CSS ([grunt-sass][18], [grunt-postcss][19]).
  - `grunt symlink` to ensure that the `/bower_components` are accessible from within the `/.tmp` ([grunt-contrib-symlink][6]).
  - `grunt compile` to do all of the above.
  - `grunt server` or `python manage.py runserver` to run just the development server ([django-admin][12]). Keeps running.
  - `grunt watch` to automatically recompile, retest and reload when files change ([grunt-contrib-watch][10]). Note that if you start the development server before the watch task, livereload will not work until you manually refresh your browser tab. Keeps running.

Browser functional tests
------------------
Start the application, then run the following from a Python virtual environment on the host.
The test uses Chromium and the real Google Maps API, so it needs network access and a configured Maps key

```sh
python -m pip install -r functional-tests/requirements.txt
python -m playwright install chromium
python -m pytest functional-tests --base-url http://127.0.0.1:8000
```

In order to remove generated files but not the `node_modules` or the `bower_components`, run `grunt clean:all` ([grunt-contrib-clean][11]).

If you want to verify the optimized assets (see below) during development, you can override the `STATICFILES_DIRS` setting in your `config.py` as follows:

    STATICFILES_DIRS = (
        os.path.join(BASE_DIR, 'dist'),
    )

this will cause the Django application to take the `index.html` and other static assets from `/dist` instead of `/.tmp`. The development server will pick up the change while running, so you don't need to restart it. Note that livereload does not work when you serve from `/dist`.

Deployment
----------
An optimized version of the static assets can be obtained by running `npm ci` followed by `npm run dist`. The optimized files are put in the `/dist` project subdirectory. In this case, most of the external libraries are fetched from CDNs in their minified forms.

You are advised to run the Django-based backend as a WSGI application from your favourite HTTP server. See [Deploying Django][20].

Serve only static assets under `/static/`.
Keep `MEDIA_ROOT` outside the public web root.

Containers
----------
A containerized setup for Podman/Docker is available. See [docs/containerization.md](docs/containerization.md) for details.

Directory reference
-------------------

    project root                 (whatever you called it)
    ├── .editorconfig            notation conventions, in-VCS
    ├── .gitignore
    ├── .tmp/                    generated static assets for dev., out-of-VCS
    ├── Gruntfile.coffee         task configuration, in-VCS
    ├── README.md                this file, in-VCS
    ├── bower.json               listing of JS deps, in-VCS
    ├── bower_components/        JS deps during development, out-of-VCS
    ├── client                   static asset sources, in-VCS
    │   ├── script
    │   │   ├── *.coffee
    │   │   └── *_test.coffee    unit tests belonging to *.coffee
    │   ├── style/
    │   └── template/
    ├── config.py                presumed to be written by you, out-of-VCS
    ├── dist/                    generated static assets for depl., out-of-VCS
    ├── functional-tests         browser tests in Python, in-VCS
    ├── manage.py                backend manager, in-VCS
    ├── media/                   file uploads, out-of-VCS
    ├── microcontact             the Django project package, in-VCS
    │   ├── *.py
    │   └── *_test.py            unit tests belonging to *.py
    ├── node_modules/            Node and Grunt dependencies, out-of-VCS
    ├── package.json             listing of Node/Grunt deps, in-VCS
    ├── recordings               the Django API application package, in-VCS
    │   ├── *.py
    │   └── *_test.py            unit tests belonging to *.py
    ├── requirements.in          top-level Python package requirements, in-VCS
    └── requirements.txt         generated pinned requirements, in-VCS


(c) 2016 Julian Gonggrijp
(c) 2017 Digital Humanities Lab, Utrecht University


[1]: https://docs.djangoproject.com/en/5.2/topics/settings/
[2]: https://docs.djangoproject.com/en/5.2/ref/settings/#databases
[3]: https://www.npmjs.com/package/grunt-contrib-coffee
[4]: https://www.npmjs.com/package/grunt-compile-handlebars
[6]: https://www.npmjs.com/package/grunt-contrib-symlink
[7]: https://www.npmjs.com/package/grunt-contrib-connect
[8]: https://www.npmjs.com/package/http-proxy
[9]: https://www.npmjs.com/package/grunt-concurrent
[10]: https://www.npmjs.com/package/grunt-contrib-watch
[11]: https://www.npmjs.com/package/grunt-contrib-clean
[12]: https://docs.djangoproject.com/en/5.2/ref/django-admin/
[13]: https://www.npmjs.com/package/grunt-contrib-handlebars
[14]: https://docs.djangoproject.com/en/5.2/topics/migrations/
[18]: https://www.npmjs.com/package/grunt-sass
[19]: https://www.npmjs.com/package/grunt-postcss
[20]: https://docs.djangoproject.com/en/5.2/howto/deployment/
[21]: https://github.com/adaptlearning/adapt_authoring/wiki/installing-ffmpeg
[22]: https://github.com/ahupp/python-magic
