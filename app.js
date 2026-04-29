document.addEventListener('DOMContentLoaded', () => {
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

            // Start Real Execution
            appendTerminal(terminalOutput, `<br><span class="output" style="color:var(--accent-blue)">[System] Sending request to backend...</span>`);

            fetch('http://127.0.0.1:5000/scan', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    target: target,
                    args: args
                })
            })
            .then(response => response.json())
            .then(data => {
                if (data.error) {
                    appendTerminal(terminalOutput, `<br><span class="output vuln">[Error] ${data.error}</span>`);
                } else if (data.output) {
                    // Escape HTML to prevent injection and format output
                    const formattedOutput = data.output
                        .replace(/&/g, "&amp;")
                        .replace(/</g, "&lt;")
                        .replace(/>/g, "&gt;")
                        .replace(/\n/g, "<br>");
                    
                    appendTerminal(terminalOutput, `<br><span class="output">${formattedOutput}</span>`);
                } else {
                    appendTerminal(terminalOutput, `<br><span class="output">No output received from backend.</span>`);
                }
            })
            .catch(error => {
                appendTerminal(terminalOutput, `<br><span class="output vuln">[Network Error] ${error.message} - Ensure the Python backend is running on port 5000.</span>`);
            })
            .finally(() => {
                appendTerminal(terminalOutput, `<br><span class="prompt">auditor@nmap-dash:~$</span> `);
                btn.innerHTML = originalBtnHtml;
                btn.disabled = false;
            });
        });
    });

    function appendTerminal(terminal, html) {
        const div = document.createElement('div');
        div.innerHTML = html;
        terminal.appendChild(div);
        terminal.scrollTop = terminal.scrollHeight;
    }
});
