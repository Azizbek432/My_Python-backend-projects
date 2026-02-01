const express = require("express");
const fs = require("fs");
const path = require("path");
const http = require("http");
const mongoose = require("mongoose");

const app = express();
const server = http.createServer(app);
const io = require("socket.io")(server);

const PORT = process.env.PORT || 3000;
const MONGO_URI = process.env.MONGO_URI || ""; // set in env for deploy
const OWNER_SECRET = process.env.OWNER_SECRET || "changeme";

app.use(express.urlencoded({ extended: false }));
app.use(express.json());
app.use(express.static(__dirname));

// MongoDB connection and schema
if (MONGO_URI) {
  mongoose
    .connect(MONGO_URI, { useNewUrlParser: true, useUnifiedTopology: true })
    .then(() => console.log("MongoDB connected"))
    .catch((err) => console.error("MongoDB err:", err));
}

const commentSchema = new mongoose.Schema({
  message: String,
  author: { type: String, default: "user" },
  time: { type: Date, default: Date.now },
});
const Comment =
  mongoose.models.Comment || mongoose.model("Comment", commentSchema);

// GET comments (DB first, fallback to comments.json)
app.get("/comments", async (req, res) => {
  try {
    let comments = [];
    if (mongoose.connection.readyState === 1) {
      comments = await Comment.find().sort({ time: 1 }).lean();
    } else {
      const DATA_FILE = path.join(__dirname, "comments.json");
      if (fs.existsSync(DATA_FILE)) {
        const raw = fs.readFileSync(DATA_FILE, "utf8");
        comments = JSON.parse(raw || "[]");
      }
    }
    comments = comments.map((c) => ({ ...c, author: c.author || "user" }));
    res.json(comments);
  } catch (err) {
    console.error("Read error", err);
    res.status(500).send("Server error");
  }
});

// POST new comment (author can be 'user' or 'owner')
// if owner, require secret in req.body.secret or environment variable
app.post("/comments", async (req, res) => {
  const message = (req.body.message || "").trim();
  let author = (req.body.author || "user").trim() || "user";
  const secret = req.body.secret || "";

  if (!message) return res.status(400).json({ error: "Empty message" });

  if (author === "owner" && secret !== OWNER_SECRET) {
    // reject owner claim silently - downgrade to user
    author = "user";
  }

  const newComment = { message, author, time: new Date() };

  try {
    if (mongoose.connection.readyState === 1) {
      const doc = await Comment.create(newComment);
      io.emit("comment", doc); // notify clients in real-time
      return res.json({ ok: true, comment: doc });
    } else {
      // fallback write to comments.json
      const DATA_FILE = path.join(__dirname, "comments.json");
      let comments = [];
      if (fs.existsSync(DATA_FILE)) {
        comments = JSON.parse(fs.readFileSync(DATA_FILE, "utf8") || "[]");
      }
      comments.push(newComment);
      fs.writeFileSync(DATA_FILE, JSON.stringify(comments, null, 2), "utf8");
      io.emit("comment", newComment);
      return res.json({ ok: true, comment: newComment });
    }
  } catch (err) {
    console.error("Write error", err);
    res.status(500).json({ error: "Server error" });
  }
});

// Socket.io connection (optional: emit existing comments on connect)
io.on("connection", async (socket) => {
  try {
    if (mongoose.connection.readyState === 1) {
      const comments = await Comment.find().sort({ time: 1 }).lean();
      socket.emit("init", comments);
    } else {
      const DATA_FILE = path.join(__dirname, "comments.json");
      if (fs.existsSync(DATA_FILE)) {
        const comments = JSON.parse(fs.readFileSync(DATA_FILE, "utf8") || "[]");
        socket.emit("init", comments);
      } else {
        socket.emit("init", []);
      }
    }
  } catch (e) {
    socket.emit("init", []);
  }
});

server.listen(PORT, () => {
  console.log(`Server running at http://localhost:${PORT}`);
});
