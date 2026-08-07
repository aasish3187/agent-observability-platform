class WebSocketClient {
  constructor(workspaceId) {
    this.workspaceId = workspaceId;
    this.ws = null;
    this.reconnectAttempts = 0;
    this.maxReconnectAttempts = 5;
    this.listeners = {
      event: new Set(),
      alert: new Set(),
      status: new Set() // For connection status updates
    };
    this.isConnecting = false;
  }

  connect() {
    if (!this.workspaceId || this.ws?.readyState === WebSocket.OPEN || this.isConnecting) {
      return;
    }

    this.isConnecting = true;
    this._notifyStatus("connecting");

    const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
    const host = window.location.host;
    const wsUrl = `${protocol}//${host}/ws/${this.workspaceId}`;
    
    try {
      this.ws = new WebSocket(wsUrl);

      this.ws.onopen = () => {
        console.log("WebSocket connected");
        this.reconnectAttempts = 0;
        this.isConnecting = false;
        this._notifyStatus("connected");
      };

      this.ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          
          if (data.type === "event" && data.payload) {
            this._notifyListeners("event", data.payload);
          } else if (data.type === "alert" && data.payload) {
            this._notifyListeners("alert", data.payload);
          } else {
            console.log("Unknown WS message:", data);
          }
        } catch (error) {
          console.error("Error parsing WS message:", error);
        }
      };

      this.ws.onclose = (event) => {
        this.isConnecting = false;
        this._notifyStatus("disconnected");
        
        if (event.code !== 1000 && this.reconnectAttempts < this.maxReconnectAttempts) {
          this.reconnectAttempts++;
          const delay = Math.min(1000 * Math.pow(2, this.reconnectAttempts), 10000);
          console.log(`WebSocket disconnected. Reconnecting in ${delay}ms...`);
          setTimeout(() => this.connect(), delay);
        }
      };

      this.ws.onerror = (error) => {
        this.isConnecting = false;
        console.error("WebSocket error:", error);
        // onclose will handle reconnect
      };
    } catch (error) {
      this.isConnecting = false;
      console.error("Failed to create WebSocket connection:", error);
    }
  }

  disconnect() {
    if (this.ws) {
      // Normal closure
      this.ws.close(1000, "User disconnected");
      this.ws = null;
    }
  }

  subscribe(type, callback) {
    if (this.listeners[type]) {
      this.listeners[type].add(callback);
    }
    return () => this.unsubscribe(type, callback);
  }

  unsubscribe(type, callback) {
    if (this.listeners[type]) {
      this.listeners[type].delete(callback);
    }
  }

  _notifyListeners(type, data) {
    if (this.listeners[type]) {
      this.listeners[type].forEach(callback => callback(data));
    }
  }
  
  _notifyStatus(status) {
    this._notifyListeners("status", status);
  }
}

// Singleton instance that gets initialized when a user logs in
let wsInstance = null;

export const getWebSocket = (workspaceId) => {
  if (!wsInstance || wsInstance.workspaceId !== workspaceId) {
    if (wsInstance) {
      wsInstance.disconnect();
    }
    if (workspaceId) {
      wsInstance = new WebSocketClient(workspaceId);
      wsInstance.connect();
    } else {
      wsInstance = null;
    }
  }
  return wsInstance;
};
