import { io } from "socket.io-client"
import { socketio_port } from "../../../../sites/common_site_config.json"

export function initSocket() {
  const siteName = window.site_name || "drive.localhost"
  const hostname = window.location.hostname

  const defaultPort = window.socketio_port || socketio_port || "9000"
  const portSuffix = window.location.port ? `:${defaultPort}` : ""
  const protocol = portSuffix ? "http" : "https"
  const url = `${protocol}://${hostname}${portSuffix}/${siteName}`

  const socket = io(url, {
    withCredentials: true,
    reconnectionAttempts: 5,
  })
  socket.on("connect_error", (err) => {
    console.warn("[Drive] Socket.IO:", err?.message || err)
  })
  return socket
}
