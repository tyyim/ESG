import click
import importlib
import subprocess
import os

@click.group()
@click.option('--debug/--no-debug', default=False)
def manager(debug):
    os.environ.setdefault('DEBUG', str(debug))
    
    # print help message
    if debug:
        from config import settings
        print(settings.dict())
    

@manager.command()
def shell():
    from config import settings
    import IPython
    # colorful
    IPython.embed(colors='neutral')

if __name__ == '__main__':
    manager()