# checkgen
A simple web app to generate a PDF of a US check (old-school way to transferring money) which you can print, sign, and give to someone.  Much easier than ordering a book of checks for the rare time you need to write one check.

To "install" and use this, first clone the project.  Then, the python virtual environment can automatically be set up and activated with [direnv](https://direnv.net/), which will use [uv](https://docs.astral.sh/uv/).  Both are highly recommended tools to use.  Once you install and set those tools, do this:

```
cd checkgen/checkgen
direnv allow
python manage.py runserver
```
You'll see a warning about Then in your web browser go to http://localhost:8000/, fill out the form, and click the "Generate PDF Check" button.

The code is small, there's no javascript or css, and you can easily inspect it to see it doesn't send any information to me or anyone else.

If you decide to host this on the web (I can in no way vouch for that being a good idea), you should at the very least edit `checkgen/checkgen/checkgen/settings.py` and change the `SECRET_KEY` to be something else.  You should really read up on deploying [django](https://www.djangoproject.com/) web apps and follow whatever instructions and good advice you find there.
