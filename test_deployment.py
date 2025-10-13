#!/usr/bin/env python3
"""
Deployment Test Script
Tests your deployed application
"""

import asyncio
import httpx
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()


async def test_deployment(url: str):
    """Test deployment endpoints"""
    
    console.print(Panel.fit(
        f"[bold cyan]Testing Deployment[/bold cyan]\n{url}",
        border_style="cyan"
    ))
    
    results = Table(title="Test Results")
    results.add_column("Endpoint", style="cyan")
    results.add_column("Status", style="magenta")
    results.add_column("Response", style="green")
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        # Test 1: Homepage
        try:
            console.print("\n[yellow]Testing homepage...[/yellow]")
            response = await client.get(url)
            status = "✅ Pass" if response.status_code == 200 else f"❌ Fail ({response.status_code})"
            content = response.text[:100] + "..." if len(response.text) > 100 else response.text
            results.add_row("/", status, f"{response.status_code}")
        except Exception as e:
            results.add_row("/", "❌ Error", str(e)[:50])
        
        # Test 2: Static files
        try:
            console.print("[yellow]Testing static files...[/yellow]")
            response = await client.get(f"{url}/static/chat.html")
            status = "✅ Pass" if response.status_code == 200 else f"❌ Fail ({response.status_code})"
            results.add_row("/static/chat.html", status, f"{response.status_code}")
        except Exception as e:
            results.add_row("/static/chat.html", "❌ Error", str(e)[:50])
        
        # Test 3: Memory API
        try:
            console.print("[yellow]Testing API endpoints...[/yellow]")
            response = await client.get(f"{url}/chat/memory")
            status = "✅ Pass" if response.status_code == 200 else f"❌ Fail ({response.status_code})"
            results.add_row("/chat/memory", status, f"{response.status_code}")
        except Exception as e:
            results.add_row("/chat/memory", "❌ Error", str(e)[:50])
        
        # Test 4: User profile API
        try:
            console.print("[yellow]Testing user profile...[/yellow]")
            response = await client.get(f"{url}/user/profile")
            status = "✅ Pass" if response.status_code == 200 else f"❌ Fail ({response.status_code})"
            results.add_row("/user/profile", status, f"{response.status_code}")
        except Exception as e:
            results.add_row("/user/profile", "❌ Error", str(e)[:50])
    
    console.print("\n")
    console.print(results)
    
    # Summary
    console.print("\n" + "="*60)
    console.print("[bold green]✅ Deployment is accessible![/bold green]" if "✅" in results.rows[0][1] else 
                  "[bold red]❌ Deployment has issues. Check the logs.[/bold red]")
    console.print("="*60)


if __name__ == "__main__":
    console.print(Panel.fit(
        "[bold]Fitness AI Coach - Deployment Tester[/bold]",
        border_style="green"
    ))
    
    # Test URLs
    urls = [
        "https://fitness-ai-agent-app.vercel.app",
        "http://localhost:8002",  # Local testing
    ]
    
    console.print("\n[cyan]Available test URLs:[/cyan]")
    for i, url in enumerate(urls, 1):
        console.print(f"  {i}. {url}")
    
    choice = input("\nEnter URL number to test (or custom URL): ").strip()
    
    if choice.isdigit() and 1 <= int(choice) <= len(urls):
        test_url = urls[int(choice) - 1]
    else:
        test_url = choice if choice.startswith("http") else urls[0]
    
    asyncio.run(test_deployment(test_url))

