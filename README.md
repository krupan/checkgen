# checkgen
A simple web app to generate a PDF of a US check (old-school way to transfer money) which you can print, sign, and give to someone.  Much easier than ordering a book of checks for the rare time you need to write one check.

It's very basic right now and I can think of several ways to make it more helpful and the checks look more checky.  You probably can too.  Pull requests are welcome.

## Installing and Running
To "install" and use this, first clone the project.  Then, the python virtual environment can automatically be set up and activated with [direnv](https://direnv.net/), which will use [uv](https://docs.astral.sh/uv/).  Both are highly recommended tools to use.  Once you install those two tools and enable direnv for your shell, do this:

```
cd checkgen/checkgen
direnv allow
python manage.py runserver
```
You'll see a warning about migrations that you can ignore, and then in your web browser go to http://localhost:8000/, fill out the form, and click the "Generate PDF Check" button.

## Privacy 
The code is small, there's no javascript or css, and you can easily inspect it to see it doesn't send any information to me or anyone else.

## Deploying
If you decide to host this on a public web server (I can in no way vouch for that being a good idea), you should at the very least edit `checkgen/checkgen/checkgen/settings.py` and change the `SECRET_KEY` to be something else.  You should also read up on deploying [django](https://www.djangoproject.com/) web apps and make whatever changes you learn are important.
