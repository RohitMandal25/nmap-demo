import os

def main():
    with open('index.html', 'r', encoding='utf-8') as f:
        html = f.read()
        
    with open('styles.css', 'r', encoding='utf-8') as f:
        css = f.read()
        
    js = """document.addEventListener('DOMContentLoaded', () => {
    // Navigation Logic
    const navItems = document.querySelectorAll('.nav-item');
    const viewSections = document.querySelectorAll('.view-section');

    navItems.forEach(item => {
        item.addEventListener('click', (e) => {
            e.preventDefault();
            navItems.forEach(nav => nav.classList.remove('active'));
            viewSections.forEach(section => section.classList.remove('active'));
            item.classList.add('active');
            const targetId = item.getAttribute('data-target');
            document.getElementById(targetId).classList.add('active');
        });
    });

    // Forms handling
    const forms = document.querySelectorAll('.scan-form');
    
    forms.forEach(form => {
        form.addEventListener('submit', (e) => {
            e.preventDefault();
            
            const targetInput = form.querySelector('.target-input');
            const target = targetInput.value;
            if (!target) return;

            const btn = form.querySelector('.btn-start-scan');
            const originalBtnHtml = btn.innerHTML;
            const terminalOutput = form.parentElement.querySelector('.terminal-output');
            
            // Build the command arguments
            let args = [];
            const checkboxes = form.querySelectorAll('input[type="checkbox"]:checked');
            checkboxes.forEach(cb => {
                args.push(cb.value);
            });
            
            const cmdPreview = `nmap ${args.join(' ')} ${target}`;
            const scanType = form.getAttribute('data-type');
            
            // UI setup for scanning
            terminalOutput.innerHTML = '';
            btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Running...';
            btn.disabled = true;
            
            appendTerminal(terminalOutput, `<span class="prompt">auditor@nmap-dash:~$</span> <span class="cmd">${cmdPreview}</span>`);

            // Start Mock Simulation
            setTimeout(() => appendTerminal(terminalOutput, `<br><span class="output" style="color:var(--accent-blue)">[Frontend Mock Mode] Generating simulated scan results...</span>`), 500);
            setTimeout(() => appendTerminal(terminalOutput, `<br><span class="output">Starting Nmap 7.94 at ${new Date().toISOString().replace('T', ' ').slice(0, 19)}</span>`), 1200);

            // Output based on scan type
            if (scanType === 'host-discovery') {
                setTimeout(() => appendTerminal(terminalOutput, `<br><span class="output">Initiating Ping Scan against ${target}</span>`), 2000);
                setTimeout(() => appendTerminal(terminalOutput, `<br><span class="output">Host is up (0.012s latency).</span>`), 3500);
                setTimeout(() => appendTerminal(terminalOutput, `<br><span class="output">MAC Address: 00:1A:2B:3C:4D:5E (Cisco Systems)</span>`), 4000);
                finishMock(5000);
            } 
            else if (scanType === 'port-scanning') {
                setTimeout(() => appendTerminal(terminalOutput, `<br><span class="output">Initiating Port Scan on ${target}</span>`), 2000);
                setTimeout(() => {
                    const mockReport = `<br><span class="output">Not shown: 997 closed ports\\nPORT    STATE SERVICE\\n<span class="highlight">22/tcp</span>  open  ssh\\n<span class="highlight">80/tcp</span>  open  http\\n<span class="highlight">443/tcp</span> open  https</span>`;
                    appendTerminal(terminalOutput, mockReport);
                }, 4000);
                finishMock(5500);
            }
            else if (scanType === 'detection') {
                setTimeout(() => appendTerminal(terminalOutput, `<br><span class="output">Initiating Service & OS Detection on ${target}</span>`), 2000);
                setTimeout(() => {
                    const mockReport = `<br><span class="output">PORT    STATE SERVICE  VERSION\\n<span class="highlight">22/tcp</span>  open  ssh      OpenSSH 8.2p1 Ubuntu 4ubuntu0.5 (Ubuntu Linux; protocol 2.0)\\n<span class="highlight">80/tcp</span>  open  http     Apache httpd 2.4.41 ((Ubuntu))\\n<span class="highlight">443/tcp</span> open  https    Apache httpd 2.4.41 ((Ubuntu))\\nDevice type: general purpose\\nRunning: Linux 4.X|5.X\\nOS CPE: cpe:/o:linux:linux_kernel:5.4\\nOS details: Linux 5.4 (Ubuntu 20.04)</span>`;
                    appendTerminal(terminalOutput, mockReport);
                }, 4500);
                finishMock(6000);
            }
            else if (scanType === 'evasion') {
                setTimeout(() => appendTerminal(terminalOutput, `<br><span class="output" style="color:var(--accent-red)">Notice: Using evasion tactics (-f, -D).</span>`), 2000);
                setTimeout(() => appendTerminal(terminalOutput, `<br><span class="output">Initiating Stealth scan with decoy (-D RND:10) on ${target}</span>`), 3500);
                setTimeout(() => {
                    const mockReport = `<br><span class="output">Host seems down. If it is really up, but blocking our ping probes, try -Pn</span>`;
                    appendTerminal(terminalOutput, mockReport);
                }, 5000);
                finishMock(6500);
            }

            function finishMock(delay) {
                setTimeout(() => {
                    appendTerminal(terminalOutput, `<br><span class="output">Nmap done: 1 IP address scanned in ${(delay/1000).toFixed(2)} seconds</span>`);
                    appendTerminal(terminalOutput, `<br><span class="prompt">auditor@nmap-dash:~$</span> `);
                    btn.innerHTML = originalBtnHtml;
                    btn.disabled = false;
                }, delay + 500);
            }
        });
    });

    function appendTerminal(terminal, html) {
        const div = document.createElement('div');
        div.innerHTML = html;
        terminal.appendChild(div);
        terminal.scrollTop = terminal.scrollHeight;
    }
});
"""
        
    html = html.replace('<link rel="stylesheet" href="styles.css">', f'<style>\n{css}\n</style>')
    html = html.replace('<script src="app.js"></script>', f'<script>\n{js}\n</script>')
    
    with open('offline_nmap.html', 'w', encoding='utf-8') as f:
        f.write(html)
        
    print("Success: offline_nmap.html created.")

if __name__ == "__main__":
    main()
