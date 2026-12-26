// Print a portable client entry resolved against this checkout. No settings are written.
'use strict';
const server={command:process.execPath,args:[require.resolve('../mcp.mjs')]};
if(process.env.NOCTURNE_PYTHON)server.env={NOCTURNE_PYTHON:process.env.NOCTURNE_PYTHON};
console.log(JSON.stringify({mcpServers:{nocturne:server}},null,2));
