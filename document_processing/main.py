import click
import os
from dotenv import load_dotenv
from document_processing.core.processor import DocumentProcessor
from document_processing.core.retriever import DocumentRetriever
from document_processing.core.generator import DraftGenerator
from document_processing.core.feedback_loop import FeedbackLoop
from rich.console import Console
from rich.panel import Panel

load_dotenv()
console = Console()

@click.group()
def cli():
    pass

@cli.command()
@click.argument('file_path', type=click.Path(exists=True))
def ingest(file_path):
    console.print(f"[bold blue]Ingesting document:[/bold blue] {file_path}")
    processor = DocumentProcessor()
    retriever = DocumentRetriever()
    
    try:
        processed_pages = processor.process_file(file_path)
        retriever.add_documents(processed_pages)
        console.print("[bold green]Success![/bold green] Document processed and indexed.")
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")

@cli.command()
@click.argument('query')
@click.option('--task', default="Summarize the key legal facts", help="The drafting task.")
def draft(query, task):
    console.print(f"[bold blue]Generating draft for:[/bold blue] {query}")
    retriever = DocumentRetriever()
    generator = DraftGenerator()
    feedback_loop = FeedbackLoop()
    
    try:
        # 1. Retrieve
        docs = retriever.retrieve(query)
        context = [d.page_content for d in docs]
        
        # 2. Get past feedback
        feedback = feedback_loop.get_relevant_feedback(task)
        
        # 3. Generate
        draft_content = generator.generate_draft(task, context, feedback)
        
        console.print(Panel(draft_content, title="Generated Draft", border_style="green"))
        
        # Save draft for potential feedback
        os.makedirs("data/drafts", exist_ok=True)
        draft_path = f"data/drafts/last_draft.txt"
        with open(draft_path, "w") as f:
            f.write(draft_content)
        console.print(f"Draft saved to {draft_path}")
        
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")

@cli.command()
@click.argument('original_path', type=click.Path(exists=True))
@click.argument('edited_path', type=click.Path(exists=True))
@click.option('--rationale', default="", help="Why was this edit made?")
def feedback(original_path, edited_path, rationale):
    feedback_loop = FeedbackLoop()
    
    try:
        with open(original_path, 'r') as f:
            original = f.read()
        with open(edited_path, 'r') as f:
            edited = f.read()
            
        feedback_loop.capture_edit(original, edited, rationale)
        console.print("[bold green]Feedback captured![/bold green] This will improve future drafts.")
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")

if __name__ == '__main__':
    cli()
