
"""
Main CLI processing script.
Run from project root: python -m scripts.process_video
"""
import sys
import os
import click

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts.render_video import main as render_main
from scripts.quick_count import main as count_main

@click.group()
def cli():
    pass

@cli.command()
def count():
    count_main()

@cli.command()
def render():
    render_main()

if __name__ == "__main__":
    cli()
