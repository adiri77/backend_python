const { spawn } = require('child_process');
const path = require('path');

console.log('Testing Python bridge from Node.js...');

function testPythonBridge() {
  return new Promise((resolve, reject) => {
    const pythonScript = path.join(__dirname, 'python_bridge.py');
    console.log('Python script path:', pythonScript);
    
    const pythonProcess = spawn('python', [pythonScript, 'process_message', 'hello']);
    
    let output = '';
    let errorOutput = '';
    
    pythonProcess.stdout.on('data', (data) => {
      output += data.toString();
      console.log('STDOUT:', data.toString());
    });
    
    pythonProcess.stderr.on('data', (data) => {
      errorOutput += data.toString();
      console.log('STDERR:', data.toString());
    });
    
    pythonProcess.on('close', (code) => {
      console.log('Process exited with code:', code);
      if (code === 0) {
        try {
          const result = JSON.parse(output);
          console.log('✅ Success! Result:', result);
          resolve(result);
        } catch (e) {
          console.error('❌ Parse error:', e);
          reject(new Error(`Failed to parse Python output: ${e.message}`));
        }
      } else {
        console.error('❌ Process failed with code:', code);
        console.error('Error output:', errorOutput);
        reject(new Error(`Python process failed with code ${code}: ${errorOutput}`));
      }
    });
    
    pythonProcess.on('error', (error) => {
      console.error('❌ Process error:', error);
      reject(new Error(`Failed to start Python process: ${error.message}`));
    });
  });
}

// Test the bridge
testPythonBridge()
  .then(result => {
    console.log('🎉 Bridge test completed successfully!');
    process.exit(0);
  })
  .catch(error => {
    console.error('💥 Bridge test failed:', error);
    process.exit(1);
  }); 