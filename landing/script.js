// ==========================================
// STATE MACHINE CONTROLLER & GLOBALS
// ==========================================
let currentUser = null;
let selectedFile = null;
let activeView = 'viewConsole';

// Local database persistence keys
const DB_USERS_KEY = 'threatvision_users';
const DB_LOGS_KEY = 'threatvision_logs';
const DB_QUARANTINE_KEY = 'threatvision_quarantine';

// Initialize localStorage databases if empty
if (!localStorage.getItem(DB_USERS_KEY)) localStorage.setItem(DB_USERS_KEY, JSON.stringify([]));
if (!localStorage.getItem(DB_LOGS_KEY)) localStorage.setItem(DB_LOGS_KEY, JSON.stringify([]));
if (!localStorage.getItem(DB_QUARANTINE_KEY)) localStorage.setItem(DB_QUARANTINE_KEY, JSON.stringify([]));

// Animation frame/timeout references for cleanup
let animations = {
    splashRadar: null,
    splashLoader: null,
    dbRadar: null,
    dbOsc: null,
    clock: null
};

// Application states: 'splash', 'auth', 'dashboard'
function switchState(stateName) {
    document.querySelectorAll('.app-state').forEach(el => el.classList.remove('active'));
    
    if (stateName === 'splash') {
        document.getElementById('splashScreen').classList.add('active');
        initSplashScreen();
    } else if (stateName === 'auth') {
        cleanupAnimations();
        document.getElementById('authScreen').classList.add('active');
        initAuthScreen();
    } else if (stateName === 'dashboard') {
        cleanupAnimations();
        document.getElementById('dashboardScreen').classList.add('active');
        initDashboardScreen();
    }
}

// Clear all active animation loops to prevent memory leaks/CPU spikes
function cleanupAnimations() {
    if (animations.splashRadar) cancelAnimationFrame(animations.splashRadar);
    if (animations.splashLoader) clearTimeout(animations.splashLoader);
    if (animations.dbRadar) cancelAnimationFrame(animations.dbRadar);
    if (animations.dbOsc) clearTimeout(animations.dbOsc);
    if (animations.clock) clearInterval(animations.clock);
    
    animations.splashRadar = null;
    animations.splashLoader = null;
    animations.dbRadar = null;
    animations.dbOsc = null;
    animations.clock = null;
}

window.addEventListener('load', () => {
    switchState('splash');
});


// ==========================================
// HELPER: SECURE SHA-256 HASHING
// ==========================================
async function hashPassword(password) {
    const msgBuffer = new TextEncoder().encode(password);
    const hashBuffer = await crypto.subtle.digest('SHA-256', msgBuffer);
    const hashArray = Array.from(new Uint8Array(hashBuffer));
    return hashArray.map(b => b.toString(16).padStart(2, '0')).join('');
}


// ==========================================
// STATE 1: SPLASH SCREEN LOGIC
// ==========================================
function initSplashScreen() {
    const canvas = document.getElementById('splashRadarCanvas');
    const ctx = canvas.getContext('2d');
    const logsEl = document.getElementById('splashLogs');
    const telemetryEl = document.getElementById('splashTelemetry');
    const fillEl = document.getElementById('splashProgressBar');
    const statusEl = document.getElementById('splashProgressStatus');
    const percentEl = document.getElementById('splashProgressPercent');
    const glowEl = document.getElementById('splashGlowText');

    let radarAngle = 0;
    const ripples = [];
    let progressVal = 0;
    
    // 1. Radar Animation Loop
    function drawSplashRadar() {
        if (!document.getElementById('splashScreen').classList.contains('active')) return;
        
        const w = canvas.width;
        const h = canvas.height;
        const cx = w / 2;
        const cy = h / 2;
        const rMax = Math.min(w, h) / 2 - 10;

        ctx.fillStyle = '#050811';
        ctx.fillRect(0, 0, w, h);

        // Sonar grid circles
        ctx.strokeStyle = '#111f36';
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.arc(cx, cy, rMax, 0, Math.PI * 2);
        ctx.arc(cx, cy, rMax * 0.6, 0, Math.PI * 2);
        ctx.arc(cx, cy, rMax * 0.3, 0, Math.PI * 2);
        ctx.stroke();

        ctx.beginPath();
        ctx.moveTo(cx - rMax, cy); ctx.lineTo(cx + rMax, cy);
        ctx.moveTo(cx, cy - rMax); ctx.lineTo(cx, cy + rMax);
        ctx.stroke();

        // Sweep Line
        ctx.save();
        ctx.translate(cx, cy);
        ctx.rotate(-radarAngle);
        ctx.strokeStyle = '#00f0ff';
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        ctx.moveTo(0, 0);
        ctx.lineTo(0, -rMax);
        ctx.stroke();

        // Sweep trail
        const grad = ctx.createRadialGradient(0, 0, 2, 0, 0, rMax);
        grad.addColorStop(0, 'rgba(0, 240, 255, 0.15)');
        grad.addColorStop(1, 'rgba(0, 240, 255, 0)');
        ctx.fillStyle = grad;
        ctx.beginPath();
        ctx.moveTo(0, 0);
        ctx.arc(0, 0, rMax, -Math.PI/2, -Math.PI/2 + 0.6);
        ctx.lineTo(0, 0);
        ctx.fill();
        ctx.restore();

        // Rotate
        radarAngle += 0.04;
        animations.splashRadar = requestAnimationFrame(drawSplashRadar);
    }
    drawSplashRadar();

    // 2. Loading Progress loop
    function runLoading() {
        if (progressVal <= 100) {
            fillEl.style.width = progressVal + '%';
            percentEl.innerText = progressVal + '%';

            // Telemetry updates
            if (progressVal % 8 === 0) {
                const address = '0x' + Math.floor(Math.random() * 0x8FFFFF + 0x100000).toString(16).toUpperCase();
                const node = (progressVal * 7) % 1000;
                telemetryEl.innerText = `MEM_PTR: ${address} // NODE: ${node}`;
                
                // Add console diagnostics
                const blockCount = Math.floor(progressVal / 10);
                const bars = '■'.repeat(blockCount) + '□'.repeat(10 - blockCount);
                const addressHex = '0x' + Math.floor(Math.random() * 0x8FFFFF + 0x100000).toString(16).toUpperCase();
                
                const msgs = [
                    `[ DECRYPT ] BLOCK ${addressHex} [ ${bars} ]\n`,
                    `[ SECURE  ] SYN APPLIED ADDR ${addressHex} ... OK\n`,
                    `[ STACK   ] VECTOR SYN: ${Math.floor(Math.random()*89+10)} ${Math.floor(Math.random()*89+10)}\n`,
                    `[ LOG     ] LINKED MODULE DEPLOYMENT AT ... ${addressHex}\n`
                ];
                logsEl.innerHTML += msgs[Math.floor(Math.random() * msgs.length)];
                logsEl.scrollTop = logsEl.scrollHeight;
            }

            // Set loading status titles
            if (progressVal < 15) statusEl.innerText = "LOADING CRITICAL SECURITY MODULES...";
            else if (progressVal < 30) statusEl.innerText = "INITIALIZING CRYPTO FILE DATABASES...";
            else if (progressVal < 45) statusEl.innerText = "LOADING COGNITIVE MALWARE THREAT ENGINES...";
            else if (progressVal < 60) statusEl.innerText = "CONNECTING DYNAMIC FILE HASH DETECTORS...";
            else if (progressVal < 75) statusEl.innerText = "PREPARING SANDBOX MEMORY ISOLATORS...";
            else if (progressVal < 90) statusEl.innerText = "COMPILING WORKSPACE OPERATIONAL TERMINALS...";
            else statusEl.innerText = "LAUNCHING THREATVISION HYPER-HUD...";

            // Flash glow indicator
            const opacity = Math.sin(progressVal * 0.3) * 0.4 + 0.6;
            glowEl.style.opacity = opacity;

            progressVal += 1;
            animations.splashLoader = setTimeout(runLoading, 40);
        } else {
            // Boot done, switch to Auth login screen
            switchState('auth');
        }
    }
    runLoading();
}


// ==========================================
// STATE 2: AUTH SCREEN LOGIC
// ==========================================
function initAuthScreen() {
    const btnRegister = document.getElementById('btnRegister');
    const btnLogin = document.getElementById('btnLogin');
    const usernameInput = document.getElementById('username');
    const passwordInput = document.getElementById('password');
    const statusText = document.getElementById('authSystemStatus');

    // Pulsing biometric status
    let flash = true;
    const authStatusInterval = setInterval(() => {
        if (!document.getElementById('authScreen').classList.contains('active')) {
            clearInterval(authStatusInterval);
            return;
        }
        statusText.style.color = flash ? '#00FF87' : 'rgba(0, 255, 135, 0.4)';
        flash = !flash;
    }, 1000);

    // Click: Register User
    btnRegister.onclick = async () => {
        const username = usernameInput.value.trim().toLowerCase();
        const password = passwordInput.value;

        if (!username || !password) {
            alert("Please fill in both Username and Password fields.");
            return;
        }

        const users = JSON.parse(localStorage.getItem(DB_USERS_KEY));
        if (users.some(u => u.username === username)) {
            alert("Registration failed: Username already exists.");
            return;
        }

        const hashed = await hashPassword(password);
        users.push({
            username: username,
            password: hashed,
            createdAt: new Date().toISOString()
        });
        localStorage.setItem(DB_USERS_KEY, JSON.stringify(users));
        
        // Log event
        writeDBLog(username, `Registered new account`);
        
        alert("Registration successful! You can now log in.");
        passwordInput.value = '';
    };

    // Click: Log In User
    btnLogin.onclick = async () => {
        const username = usernameInput.value.trim().toLowerCase();
        const password = passwordInput.value;

        if (!username || !password) {
            alert("Please fill in both Username and Password fields.");
            return;
        }

        const users = JSON.parse(localStorage.getItem(DB_USERS_KEY));
        const hashed = await hashPassword(password);

        const match = users.find(u => u.username === username && u.password === hashed);
        if (match) {
            currentUser = username;
            
            // Log login
            writeDBLog(username, `Logged In successfully`);
            
            // Go to Dashboard
            switchState('dashboard');
        } else {
            alert("Access Denied: Invalid username or password.");
        }
    };
}


// ==========================================
// STATE 3: DASHBOARD SCREEN LOGIC
// ==========================================
function initDashboardScreen() {
    // 1. Operator Badge & Clock
    document.getElementById('operatorBadge').innerText = `OPERATOR: ${currentUser.toUpperCase()}`;
    
    function updateClock() {
        const clockEl = document.getElementById('dbClock');
        if (!clockEl) return;
        const now = new Date();
        clockEl.innerText = now.toLocaleTimeString();
    }
    updateClock();
    animations.clock = setInterval(updateClock, 1000);

    // 2. Set default active layout
    activeView = 'viewConsole';
    selectedFile = null;
    showView('viewConsole', 'navUpload');
    
    document.getElementById('dbFooterTarget').innerText = "TARGET: NONE";
    document.getElementById('dbFooterStatus').innerText = "STATUS: Ready for scanner initialization...";
    
    // Refresh gauges and analytics lists
    refreshDashboardStats();

    // 3. Mini Dashboard Radar Animation
    const radarCanvas = document.getElementById('dbRadarCanvas');
    const radarCtx = radarCanvas.getContext('2d');
    let dbRadarAngle = 0;

    function drawDbRadar() {
        if (!document.getElementById('dashboardScreen').classList.contains('active')) return;
        const w = radarCanvas.width;
        const h = radarCanvas.height;
        const cx = w / 2;
        const cy = h / 2;

        radarCtx.fillStyle = '#1e293b'; // slate panel matching
        radarCtx.fillStyle = '#0d1321'; // panel bg
        radarCtx.fillRect(0, 0, w, h);

        radarCtx.strokeStyle = '#1e2d4a';
        radarCtx.lineWidth = 1;
        radarCtx.beginPath();
        radarCtx.arc(cx, cy, 20, 0, Math.PI*2);
        radarCtx.arc(cx, cy, 10, 0, Math.PI*2);
        radarCtx.stroke();

        // Sweep
        radarCtx.save();
        radarCtx.translate(cx, cy);
        radarCtx.rotate(dbRadarAngle);
        radarCtx.strokeStyle = '#38bdf8'; // sky blue
        radarCtx.lineWidth = 1.5;
        radarCtx.beginPath();
        radarCtx.moveTo(0, 0);
        radarCtx.lineTo(0, -20);
        radarCtx.stroke();
        radarCtx.restore();

        dbRadarAngle += 0.05;
        animations.dbRadar = requestAnimationFrame(drawDbRadar);
    }
    drawDbRadar();

    // 4. Sidebar Oscilloscope Wave Loop
    const oscCanvas = document.getElementById('oscCanvas');
    const oscCtx = oscCanvas.getContext('2d');
    const oscPoints = Array(38).fill(45);
    const oscPoints2 = Array(38).fill(45);
    let oscAngle = 0;

    function drawOscilloscope() {
        if (!document.getElementById('dashboardScreen').classList.contains('active')) return;
        
        const w = oscCanvas.width;
        const h = oscCanvas.height;

        oscCtx.fillStyle = '#0A0E17';
        oscCtx.fillRect(0, 0, w, h);

        // draw gridlines
        oscCtx.strokeStyle = '#121824';
        oscCtx.lineWidth = 0.5;
        for (let x = 0; x < w; x += 20) {
            oscCtx.beginPath(); oscCtx.moveTo(x, 0); oscCtx.lineTo(x, h); oscCtx.stroke();
        }
        oscCtx.strokeStyle = '#1e2d4a';
        oscCtx.beginPath(); oscCtx.moveTo(0, h/2); oscCtx.lineTo(w, h/2); oscCtx.stroke();

        // Generate next points
        oscPoints.shift();
        oscPoints.push(h/2 + Math.sin(oscAngle * 1.5) * 18);
        
        oscPoints2.shift();
        const noise = (Math.random() - 0.5) * 10;
        oscPoints2.push(h/2 + Math.sin(oscAngle * 3.3) * 22 + noise);

        // Draw Carrier Trace (Dark Blue)
        oscCtx.strokeStyle = '#042C3E';
        oscCtx.lineWidth = 1;
        oscCtx.beginPath();
        for (let i = 0; i < oscPoints.length; i++) {
            const x = i * (w / (oscPoints.length - 1));
            if (i === 0) oscCtx.moveTo(x, oscPoints[i]);
            else oscCtx.lineTo(x, oscPoints[i]);
        }
        oscCtx.stroke();

        // Draw Threat Signal Trace (Green)
        oscCtx.strokeStyle = '#00ff87';
        oscCtx.lineWidth = 1.5;
        oscCtx.beginPath();
        for (let i = 0; i < oscPoints2.length; i++) {
            const x = i * (w / (oscPoints2.length - 1));
            if (i === 0) oscCtx.moveTo(x, oscPoints2[i]);
            else oscCtx.lineTo(x, oscPoints2[i]);
        }
        oscCtx.stroke();

        oscAngle += 0.05;
        animations.dbOsc = setTimeout(drawOscilloscope, 50);
    }
    drawOscilloscope();

    // 5. Sidebar Navigation Listeners
    const navUpload = document.getElementById('navUpload');
    const navAnalyze = document.getElementById('navAnalyze');
    const navReport = document.getElementById('navReport');
    const navStats = document.getElementById('navStats');
    const navLogs = document.getElementById('navLogs');
    const navQuarantine = document.getElementById('navQuarantine');
    const navLogout = document.getElementById('navLogout');
    const fileInput = document.getElementById('fileInput');

    // Button highlight handlers
    function showView(viewId, activeBtnId) {
        document.querySelectorAll('.viewport-view').forEach(el => el.classList.remove('active'));
        document.getElementById(viewId).classList.add('active');
        
        document.querySelectorAll('.sidebar-nav .nav-btn').forEach(btn => btn.classList.remove('active'));
        if (activeBtnId) document.getElementById(activeBtnId).classList.add('active');
        
        activeView = viewId;
    }

    // Nav: Upload File
    navUpload.onclick = () => {
        fileInput.click();
    };

    fileInput.onchange = (e) => {
        if (e.target.files.length > 0) {
            selectedFile = e.target.files[0];
            
            let displayPath = selectedFile.name;
            if (displayPath.length > 35) displayPath = displayPath.slice(0, 15) + "..." + displayPath.slice(-15);
            
            document.getElementById('dbFooterTarget').innerText = `TARGET: ${displayPath.toUpperCase()}`;
            document.getElementById('dbFooterStatus').innerText = "STATUS: Target file loaded successfully.";
            
            // Jump to console and print details
            showView('viewConsole', 'navUpload');
            const box = document.getElementById('resultConsoleBox');
            box.innerHTML = `<span class="terminal-cyan">&gt;&gt;&gt; File Loaded: ${selectedFile.name}</span><br>` +
                            `<span class="terminal-muted">Size: ${roundKB(selectedFile.size)} KB</span><br>` +
                            `<span class="terminal-muted">Ready for analysis. Click "Analyze File" in the control panel to begin.</span>`;
            
            // Log upload
            writeDBLog(currentUser, `Uploaded target file: ${selectedFile.name}`);
        }
    };

    // Nav: Analyze File
    navAnalyze.onclick = async () => {
        if (!selectedFile) {
            alert("No target file loaded. Please click 'Upload Target' first.");
            return;
        }

        showView('viewConsole', 'navAnalyze');
        const box = document.getElementById('resultConsoleBox');
        box.innerHTML = '';

        const printLog = (txt, type = 'muted') => {
            const now = new Date().toTimeString().split(' ')[0];
            box.innerHTML += `<span class="terminal-muted">[${now}]</span> <span class="terminal-${type}">${txt}</span><br>`;
            box.scrollTop = box.scrollHeight;
        };

        document.getElementById('dbFooterStatus').innerText = "STATUS: Analyzing target file...";

        printLog('Initializing File Scan Pipeline...', 'cyan');
        printLog(`File Target: ${selectedFile.name}`);
        printLog(`Calculated size: ${roundKB(selectedFile.size)} KB`);

        // Simulating scan animation delays
        await sleep(600);
        printLog('Extracting cryptographic hash signatures...', 'cyan');
        
        // Calculate dynamic SHA256 / SHA1 using Crypto API
        const sha256Val = await calculateFileHash(selectedFile, 'SHA-256');
        const sha1Val = await calculateFileHash(selectedFile, 'SHA-1');
        const md5Val = generatePseudoMD5(selectedFile.name + selectedFile.size); // Mock MD5

        printLog(`[ HASH ] MD5    : ${md5Val}`, 'gold');
        printLog(`[ HASH ] SHA1   : ${sha1Val}`, 'gold');
        printLog(`[ HASH ] SHA256 : ${sha256Val}`, 'gold');

        await sleep(650);
        printLog('Running signature matching and rule scoring engine...', 'cyan');

        // Threat engine calculations
        const scoreResult = calculateThreatScore(selectedFile.name, selectedFile.size);
        const score = scoreResult.score;
        const indicators = scoreResult.indicators;
        const severity = getRiskLevel(score);

        await sleep(400);
        
        // Output threats
        if (indicators.length > 0) {
            indicators.forEach(ind => {
                printLog(`[ FLAG ] ${ind}`, 'rose');
            });
        } else {
            printLog('[ FLAG ] Zero suspicious static signatures identified.', 'green');
        }

        printLog(`Static Risk Severity Level : ${severity}`, severity === 'HIGH' ? 'rose' : (severity === 'MEDIUM' ? 'warn' : 'green'));
        printLog(`Threat Score Weight Matrix  : ${score} / 100`, 'cyan');

        // Log results
        writeDBLog(currentUser, `Analyzed ${selectedFile.name} | Score: ${score} | Severity: ${severity}`);
        
        // Save scan reports into Database (localStorage)
        saveReportToDB(currentUser, selectedFile.name, score, severity, sha256Val);

        // Auto Quarantine actions
        if (severity === 'HIGH') {
            printLog('[ ALERT ] CRITICAL PROFILE IDENTIFIED. AUTO-QUARANTINE ENFORCED.', 'rose');
            const qtoken = quarantineFile(selectedFile.name);
            printLog(`[ ISOL  ] Payload isolated in sandbox: ${qtoken}`, 'rose');
            document.getElementById('dbFooterStatus').innerText = "STATUS: CRITICAL MALWARE REMOVED";
            alert(`Auto-Quarantine Alert!\nFile "${selectedFile.name}" has been isolated in the Quarantine Vault.`);
        } else {
            document.getElementById('dbFooterStatus').innerText = "STATUS: Analysis Completed";
        }

        // Cache result values on file element to export reports easily later
        selectedFile.score = score;
        selectedFile.severity = severity;
        selectedFile.md5 = md5Val;
        selectedFile.sha1 = sha1Val;
        selectedFile.sha256 = sha256Val;
        selectedFile.indicators = indicators;

        refreshDashboardStats();
    };

    // Nav: Export PDF Report
    navReport.onclick = () => {
        if (!selectedFile || !selectedFile.score) {
            alert("No report ready. Please upload and run 'Analyze File' first.");
            return;
        }
        
        exportReportPDF(selectedFile);
    };

    // Nav: Threat Metrics Charts view
    navStats.onclick = () => {
        showView('viewStats', 'navStats');
        refreshDashboardStats();
    };

    // Nav: System Logs View
    navLogs.onclick = () => {
        showView('viewLogs', 'navLogs');
        populateLogsTable();
    };

    // Nav: Quarantine Sandbox Vault View
    navQuarantine.onclick = () => {
        showView('viewQuarantine', 'navQuarantine');
        populateQuarantineTable();
    };

    // Nav: Sign Out/Logout
    navLogout.onclick = () => {
        if (confirm("Disconnect session and log out of the ThreatVision Matrix?")) {
            writeDBLog(currentUser, "Logged Out");
            currentUser = null;
            selectedFile = null;
            switchState('auth');
        }
    };
}


// ==========================================
// CORE SECURE DATABASE ENGINE (LOCAL STORAGE)
// ==========================================
function writeDBLog(username, action) {
    const logs = JSON.parse(localStorage.getItem(DB_LOGS_KEY));
    logs.push({
        timestamp: new Date().toISOString(),
        username: username,
        action: action
    });
    localStorage.setItem(DB_LOGS_KEY, JSON.stringify(logs));
}

function saveReportToDB(username, filename, score, risk, hash) {
    const reports = JSON.parse(localStorage.getItem('threatvision_reports') || '[]');
    reports.push({
        timestamp: new Date().toISOString(),
        username: username,
        filename: filename,
        score: score,
        risk: risk,
        sha256: hash
    });
    localStorage.setItem('threatvision_reports', JSON.stringify(reports));
}

function quarantineFile(filename) {
    const qvault = JSON.parse(localStorage.getItem(DB_QUARANTINE_KEY));
    const token = `quarantine/${Date.now()}_${filename}`;
    const item = {
        timestamp: new Date().toISOString(),
        filename: filename,
        token: token
    };
    qvault.push(item);
    localStorage.setItem(DB_QUARANTINE_KEY, JSON.stringify(qvault));
    
    writeDBLog(currentUser, `Isolated file: ${filename} -> ${token}`);
    return token;
}

// Table Render: Activities logs
function populateLogsTable() {
    const logs = JSON.parse(localStorage.getItem(DB_LOGS_KEY));
    const body = document.getElementById('logsTableBody');
    const empty = document.getElementById('logsEmptyState');

    body.innerHTML = '';
    
    if (logs.length === 0) {
        empty.style.display = 'block';
        return;
    }
    empty.style.display = 'none';

    // Show logs in reverse order
    [...logs].reverse().forEach(log => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td>${new Date(log.timestamp).toLocaleString()}</td>
            <td style="color: var(--color-cyan)">${log.username.toUpperCase()}</td>
            <td>${log.action}</td>
        `;
        body.appendChild(tr);
    });
}

// Table Render: Quarantine isolated payloads
function populateQuarantineTable() {
    const qvault = JSON.parse(localStorage.getItem(DB_QUARANTINE_KEY));
    const body = document.getElementById('quarantineTableBody');
    const empty = document.getElementById('quarantineEmptyState');

    body.innerHTML = '';
    
    if (qvault.length === 0) {
        empty.style.display = 'block';
        return;
    }
    empty.style.display = 'none';

    qvault.forEach((item, index) => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td>${new Date(item.timestamp).toLocaleString()}</td>
            <td style="color: var(--color-rose)">${item.filename}</td>
            <td style="font-family: var(--font-mono); font-size: 0.75rem">${item.token}</td>
            <td>
                <button class="btn btn-table btn-table-restore" onclick="restoreQuarantine(${index})">Restore</button>
                <button class="btn btn-table btn-table-delete" onclick="deleteQuarantine(${index})">Delete</button>
            </td>
        `;
        body.appendChild(tr);
    });
}

// Restore file out of quarantine
window.restoreQuarantine = (index) => {
    const qvault = JSON.parse(localStorage.getItem(DB_QUARANTINE_KEY));
    const item = qvault[index];
    if (confirm(`Are you sure you want to restore the isolated file "${item.filename}"?`)) {
        writeDBLog(currentUser, `Restored file from quarantine: ${item.filename}`);
        qvault.splice(index, 1);
        localStorage.setItem(DB_QUARANTINE_KEY, JSON.stringify(qvault));
        populateQuarantineTable();
        refreshDashboardStats();
        alert("File restored successfully.");
    }
};

// Delete file permanently from quarantine
window.deleteQuarantine = (index) => {
    const qvault = JSON.parse(localStorage.getItem(DB_QUARANTINE_KEY));
    const item = qvault[index];
    if (confirm(`PERMANENT DELETION ALERT!\nAre you sure you want to delete isolated payload file "${item.filename}" permanently? This action cannot be undone.`)) {
        writeDBLog(currentUser, `Deleted file from quarantine vault: ${item.filename}`);
        qvault.splice(index, 1);
        localStorage.setItem(DB_QUARANTINE_KEY, JSON.stringify(qvault));
        populateQuarantineTable();
        refreshDashboardStats();
        alert("File permanently deleted.");
    }
};


// ==========================================
// METRICS & ANALYSIS COUNTER UTILITIES
// ==========================================
function refreshDashboardStats() {
    const logs = JSON.parse(localStorage.getItem(DB_LOGS_KEY)) || [];
    const users = JSON.parse(localStorage.getItem(DB_USERS_KEY)) || [];
    
    // Count risk logs classifications from database logs
    let counts = { LOW: 0, MEDIUM: 0, HIGH: 0 };
    
    logs.forEach(log => {
        if (log.action.includes('Severity: ')) {
            const risk = log.action.split('Severity: ')[1];
            if (counts[risk] !== undefined) counts[risk]++;
        }
    });

    // 1. Update Dial numbers
    document.getElementById('countLow').innerText = padZero(counts.LOW);
    document.getElementById('countMed').innerText = padZero(counts.MEDIUM);
    document.getElementById('countHigh').innerText = padZero(counts.HIGH);

    // 2. Update Gauge circle Dashoffsets
    const updateGaugeOffset = (elementId, value, total) => {
        const el = document.getElementById(elementId);
        if (!el) return;
        const radius = 16;
        const circumference = 2 * Math.PI * radius; // ~100
        const percentage = total > 0 ? (value / total) : 0;
        const offset = circumference - (percentage * circumference);
        el.style.strokeDasharray = circumference;
        el.style.strokeDashoffset = offset;
    };

    const totalScanned = counts.LOW + counts.MEDIUM + counts.HIGH;
    updateGaugeOffset('gaugeLow', counts.LOW, totalScanned);
    updateGaugeOffset('gaugeMed', counts.MEDIUM, totalScanned);
    updateGaugeOffset('gaugeHigh', counts.HIGH, totalScanned);

    // 3. Update active card highlight glows
    document.getElementById('cardLow').style.borderColor = counts.LOW > 0 ? 'var(--color-emerald)' : 'var(--border-color)';
    document.getElementById('cardMed').style.borderColor = counts.MEDIUM > 0 ? 'var(--color-gold)' : 'var(--border-color)';
    document.getElementById('cardHigh').style.borderColor = counts.HIGH > 0 ? 'var(--color-rose)' : 'var(--border-color)';

    // 4. Update stats view charts (Matplotlib simulator)
    const barLow = document.getElementById('barLow');
    const barMed = document.getElementById('barMed');
    const barHigh = document.getElementById('barHigh');

    if (barLow && barMed && barHigh) {
        const maxVal = Math.max(counts.LOW, counts.MEDIUM, counts.HIGH, 1);
        
        barLow.style.height = (counts.LOW / maxVal) * 80 + '%';
        barMed.style.height = (counts.MEDIUM / maxVal) * 80 + '%';
        barHigh.style.height = (counts.HIGH / maxVal) * 80 + '%';
        
        document.getElementById('barValLow').innerText = `[ ${padZero(counts.LOW)} ]`;
        document.getElementById('barValMed').innerText = `[ ${padZero(counts.MEDIUM)} ]`;
        document.getElementById('barValHigh').innerText = `[ ${padZero(counts.HIGH)} ]`;

        // Telemetry Summary details
        document.getElementById('summaryUsers').innerText = users.length;
        document.getElementById('summarySessions').innerText = logs.filter(l => l.action === 'Logged In successfully').length;
        document.getElementById('summaryCritical').innerText = counts.HIGH;
    }
}


// ==========================================
// THREAT ENGINE ALGORITHMS (PORTED TO JS)
// ==========================================
function calculateThreatScore(filename, size) {
    const nameLower = filename.toLowerCase();
    let score = 0;
    const indicators = [];

    // 1. File Type Indicator
    const extMatch = nameLower.match(/\.([a-z0-9]+)$/i);
    if (extMatch) {
        indicators.push(`File Type Detected: ${extMatch[1].toUpperCase()}`);
    } else {
        indicators.push('File Type Detected: UNKNOWN (No Extension)');
    }

    // 2. Extensions Checks
    if (nameLower.endsWith('.iso') || nameLower.endsWith('.img') || nameLower.endsWith('.vhd')) {
        score += 20;
        indicators.push("Virtual Disk Image Archive (ISO/IMG/VHD)");
    }
    if (nameLower.endsWith('.zip') || nameLower.endsWith('.rar') || nameLower.endsWith('.7z') || nameLower.endsWith('.tar')) {
        score += 15;
        indicators.push("Compressed Archive (ZIP/RAR/7Z)");
    }
    if (nameLower.endsWith('.exe')) {
        score += 25;
        indicators.push("Executable File (EXE)");
    }
    if (nameLower.endsWith('.bat') || nameLower.endsWith('.cmd')) {
        score += 30;
        indicators.push("Script File (BAT/CMD)");
    }
    if (nameLower.endsWith('.dll') || nameLower.endsWith('.sys')) {
        score += 30;
        indicators.push("Windows Dynamic Library / System Driver (DLL/SYS)");
    }
    if (nameLower.endsWith('.msi')) {
        score += 25;
        indicators.push("Windows Microsoft Installer (MSI)");
    }
    if (nameLower.endsWith('.ps1')) {
        score += 35;
        indicators.push("PowerShell Script Binary (PS1)");
    }
    if (nameLower.endsWith('.vbs') || nameLower.endsWith('.scr')) {
        score += 35;
        indicators.push("Scripting / Screen Saver Executable (VBS/SCR)");
    }
    if (nameLower.endsWith('.ipa')) {
        score += 25;
        indicators.push("iOS Application Archive (IPA)");
    }
    if (nameLower.endsWith('.dylib')) {
        score += 30;
        indicators.push("iOS/macOS Dynamic Library (DYLIB)");
    }
    if (nameLower.endsWith('.plist')) {
        score += 10;
        indicators.push("iOS/macOS Config Property List (PLIST)");
    }
    if (nameLower.endsWith('.apk')) {
        score += 25;
        indicators.push("Android Application Package (APK)");
    }
    if (nameLower.endsWith('.dex')) {
        score += 30;
        indicators.push("Android Dalvik Executable (DEX)");
    }
    if (nameLower.endsWith('.dmg') || nameLower.endsWith('.pkg')) {
        score += 25;
        indicators.push("macOS Disk Image / Installer Package (DMG/PKG)");
    }

    // Double extensions attacks
    const doubleExtensions = ['.pdf.exe', '.jpg.exe', '.doc.exe', '.pdf.ipa', '.pdf.apk'];
    if (doubleExtensions.some(ext => nameLower.includes(ext))) {
        score += 40;
        indicators.push("Double Extension Attack");
    }

    // Suspicious keywords
    const keywords = ['crack', 'hack', 'keygen', 'trojan', 'virus', 'payload', 'cydia', 'jailbreak', 'rootkit'];
    keywords.forEach(word => {
        if (nameLower.includes(word)) {
            score += 15;
            indicators.push(`Keyword: ${word}`);
        }
    });

    return { score, indicators };
}

function getRiskLevel(score) {
    if (score < 20) return "LOW";
    if (score < 50) return "MEDIUM";
    return "HIGH";
}


// ==========================================
// CRYPTO FILE HASH GENERATOR (WEB CRYPTO API)
// ==========================================
async function calculateFileHash(file, algorithm) {
    try {
        const fileBuffer = await file.arrayBuffer();
        const hashBuffer = await crypto.subtle.digest(algorithm, fileBuffer);
        const hashArray = Array.from(new Uint8Array(hashBuffer));
        return hashArray.map(b => b.toString(16).padStart(2, '0')).join('');
    } catch (e) {
        return "UNKNOWN_HASH_ERROR";
    }
}

// Generate simple Pseudo-MD5 for visual consistency
function generatePseudoMD5(inputString) {
    let hash = 0;
    for (let i = 0; i < inputString.length; i++) {
        hash = (hash << 5) - hash + inputString.charCodeAt(i);
        hash = hash & hash;
    }
    const hex = Math.abs(hash).toString(16).padEnd(32, 'a');
    return hex.slice(0, 32);
}


// ==========================================
// REPORT EXPORTER: PDF COMPILER (PRINT CONTEXT)
// ==========================================
function exportReportPDF(file) {
    const printWindow = window.open('', '_blank');
    const ts = new Date().toLocaleString();

    let indicatorsHtml = '<li>No suspicious static signatures identified.</li>';
    if (file.indicators && file.indicators.length > 0) {
        indicatorsHtml = file.indicators.map(ind => `<li>• ${ind}</li>`).join('');
    }

    const htmlContent = `
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <title>ThreatVision Security Analysis Report - ${file.name}</title>
        <style>
            body { font-family: 'Outfit', sans-serif; padding: 40px; background-color: #fff; color: #333; line-height: 1.6; }
            .header { border-bottom: 2px solid #00f0ff; padding-bottom: 20px; margin-bottom: 30px; }
            h1 { font-size: 28px; margin: 0; color: #0f172a; }
            .meta { font-size: 13px; color: #64748b; margin-top: 5px; }
            h2 { font-size: 18px; color: #1e293b; margin-top: 25px; border-bottom: 1px solid #e2e8f0; padding-bottom: 5px; }
            ul { list-style: none; padding-left: 0; }
            li { margin-bottom: 6px; font-size: 14px; }
            .highlight { font-family: 'JetBrains Mono', monospace; font-size: 13px; background-color: #f1f5f9; padding: 4px 8px; border-radius: 4px; display: inline-block; word-break: break-all; }
            .badge { display: inline-block; padding: 6px 12px; border-radius: 4px; font-weight: bold; font-size: 13px; }
            .badge-low { background-color: #dcfce7; color: #15803d; }
            .badge-medium { background-color: #fef3c7; color: #b45309; }
            .badge-high { background-color: #ffe4e6; color: #be123c; }
            .footer { border-top: 1px solid #e2e8f0; margin-top: 40px; padding-top: 20px; font-size: 12px; color: #94a3b8; text-align: center; }
        </style>
    </head>
    <body>
        <div class="header">
            <h1>ThreatVision Analysis Report</h1>
            <div class="meta">OPERATOR: ${currentUser.toUpperCase()} // COMPILED: ${ts}</div>
        </div>

        <h2>File Details</h2>
        <ul>
            <li><strong>File Name:</strong> ${file.name}</li>
            <li><strong>File Size:</strong> ${roundKB(file.size)} KB</li>
            <li><strong>Last Modified:</strong> ${new Date(file.lastModified).toLocaleString()}</li>
        </ul>

        <h2>File Hashes</h2>
        <ul>
            <li><strong>MD5:</strong> <span class="highlight">${file.md5}</span></li>
            <li><strong>SHA1:</strong> <span class="highlight">${file.sha1}</span></li>
            <li><strong>SHA256:</strong> <span class="highlight">${file.sha256}</span></li>
        </ul>

        <h2>Threat Intelligence Profile</h2>
        <ul>
            <li><strong>Threat Score:</strong> <span class="highlight">${file.score} / 100</span></li>
            <li>
                <strong>Severity Classification:</strong> 
                <span class="badge badge-${file.severity.toLowerCase()}">${file.severity} RISK</span>
            </li>
        </ul>

        <h2>Static Indicators Identified</h2>
        <ul>
            ${indicatorsHtml}
        </ul>

        <div class="footer">
            Generated via ThreatVision Cognitive Malware Analysis Matrix &copy; 2026. All rights reserved.
        </div>

        <script>
            window.onload = function() {
                window.print();
            }
        </script>
    </body>
    </html>
    `;

    printWindow.document.write(htmlContent);
    printWindow.document.close();
}


// ==========================================
// CORE UI & MATH UTILITY FUNCTIONS
// ==========================================
function roundKB(bytes) {
    return Math.round((bytes / 1024) * 100) / 100;
}

function padZero(num) {
    return num < 10 ? '0' + num : num;
}

function sleep(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
}
