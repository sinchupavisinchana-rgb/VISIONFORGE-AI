
import { useEffect, useState } from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer
} from "recharts";

import {
  Activity,
  BrainCircuit,
  Camera,
  Video,
  ScanEye,
  Database,
  RefreshCw,
  LayoutDashboard,
  Settings,
  ShieldCheck,
  Zap,
  Upload,
  FileImage,
  Play,
  CheckCircle2,
  AlertCircle,
  ArrowLeft,
  Clock,
  Target
} from "lucide-react";

import "./App.css";

const API = "http://127.0.0.1:8000";

const pageStyle = {
  padding: "28px",
  color: "#eaf2ff"
};

const panelStyle = {
  background: "#101e30",
  border: "1px solid #263951",
  borderRadius: "14px",
  padding: "24px",
  marginBottom: "22px"
};

const fieldStyle = {
  width: "100%",
  padding: "12px",
  marginTop: "8px",
  background: "#091525",
  color: "#eaf2ff",
  border: "1px solid #344861",
  borderRadius: "8px"
};

const primaryButton = {
  display: "inline-flex",
  alignItems: "center",
  justifyContent: "center",
  gap: "9px",
  padding: "12px 20px",
  background: "#12bfd0",
  color: "#061321",
  border: "none",
  borderRadius: "8px",
  fontWeight: 700,
  cursor: "pointer"
};

function getErrorMessage(data, fallback) {
  if (typeof data?.detail === "string") return data.detail;
  if (Array.isArray(data?.detail)) {
    return data.detail.map((item) => item.msg).join(", ");
  }
  return fallback;
}

function UploadWorkspace({ type, onBack, onCompleted }) {
  const isImage = type === "image";

  const [file, setFile] = useState(null);
  const [confidence, setConfidence] = useState(0.25);
  const [classes, setClasses] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);
  const [originalPreview, setOriginalPreview] = useState("");

  useEffect(() => {
    if (!file || !isImage) {
      setOriginalPreview("");
      return;
    }

    const url = URL.createObjectURL(file);
    setOriginalPreview(url);

    return () => URL.revokeObjectURL(url);
  }, [file, isImage]);

  function handleFileChange(event) {
    const selected = event.target.files?.[0] || null;
    setFile(selected);
    setResult(null);
    setError("");
  }

  async function handleSubmit(event) {
    event.preventDefault();

    if (!file) {
      setError(`Please select a ${isImage ? "image" : "video"} first.`);
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    const formData = new FormData();
    formData.append("file", file);
    formData.append("confidence", String(confidence));

    if (isImage && classes.trim()) {
      formData.append("classes", classes.trim());
    }

    try {
      const endpoint = isImage
        ? `${API}/api/v1/images/detect`
        : `${API}/api/v1/videos/track`;

      const response = await fetch(endpoint, {
        method: "POST",
        body: formData
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          getErrorMessage(data, `Request failed: HTTP ${response.status}`)
        );
      }

      setResult(data);
      onCompleted();
    } catch (err) {
      setError(
        err.message ||
        "Unable to connect to the backend. Check that FastAPI is running."
      );
    } finally {
      setLoading(false);
    }
  }

  const analysisId = result?.analysis_id || result?.id;

  const annotatedUrl = analysisId
    ? isImage
      ? `${API}/api/v1/images/${analysisId}/annotated`
      : `${API}/api/v1/videos/${analysisId}/annotated`
    : null;

  const resultClasses =
    result?.class_counts ||
    result?.detection_summary ||
    {};

  return (
    <section style={pageStyle}>
      <button
        onClick={onBack}
        style={{
          ...primaryButton,
          background: "#1b3048",
          color: "#eaf2ff",
          marginBottom: "24px"
        }}
      >
        <ArrowLeft size={17} />
        Back to Dashboard
      </button>

      <div style={{ marginBottom: "25px" }}>
        <div style={{ color: "#18c9dc", fontSize: "12px", fontWeight: 700 }}>
          VISIONFORGE AI / {isImage ? "IMAGE INTELLIGENCE" : "VIDEO INTELLIGENCE"}
        </div>

        <h1 style={{ fontSize: "30px", margin: "10px 0" }}>
          {isImage ? "Image Intelligence" : "Video Intelligence"}
        </h1>

        <p style={{ color: "#9aabc0" }}>
          {isImage
            ? "Upload an image and detect objects using the YOLO11n AI engine."
            : "Upload a video and track objects across frames using YOLO11n and ByteTrack."}
        </p>
      </div>

      <form onSubmit={handleSubmit}>
        <div style={panelStyle}>
          <h3 style={{ marginTop: 0 }}>
            <Upload size={19} style={{ verticalAlign: "middle", marginRight: 8 }} />
            Upload {isImage ? "Image" : "Video"}
          </h3>

          <label style={{ display: "block", color: "#aebbd0" }}>
            Select {isImage ? "an image" : "a video"} file

            <input
              type="file"
              accept={
                isImage
                  ? ".jpg,.jpeg,.png,.webp,image/*"
                  : ".mp4,.avi,.mov,.mkv,video/*"
              }
              onChange={handleFileChange}
              style={fieldStyle}
            />
          </label>

          <p style={{ color: "#8295ad", fontSize: "12px" }}>
            {isImage
              ? "Supported: JPG, JPEG, PNG, WEBP · Maximum 15 MB"
              : "Supported: MP4, AVI, MOV, MKV · Maximum 100 MB"}
          </p>

          {file && (
            <div style={{
              marginTop: "14px",
              padding: "12px",
              borderRadius: "8px",
              background: "#0a1929",
              color: "#18c9dc"
            }}>
              <FileImage size={17} style={{ verticalAlign: "middle", marginRight: 8 }} />
              {file.name} · {(file.size / (1024 * 1024)).toFixed(2)} MB
            </div>
          )}

          {isImage && originalPreview && (
            <img
              src={originalPreview}
              alt="Selected original"
              style={{
                display: "block",
                maxWidth: "100%",
                maxHeight: "300px",
                objectFit: "contain",
                marginTop: "18px",
                borderRadius: "10px"
              }}
            />
          )}
        </div>

        <div style={panelStyle}>
          <h3 style={{ marginTop: 0 }}>Detection Configuration</h3>

          <label style={{ display: "block" }}>
            Confidence threshold: <strong>{confidence.toFixed(2)}</strong>

            <input
              type="range"
              min="0.05"
              max="0.95"
              step="0.05"
              value={confidence}
              onChange={(event) => setConfidence(Number(event.target.value))}
              style={{ width: "100%", marginTop: "15px" }}
            />
          </label>

          {isImage && (
            <label style={{ display: "block", marginTop: "20px", color: "#aebbd0" }}>
              Filter object classes (optional)

              <input
                type="text"
                value={classes}
                onChange={(event) => setClasses(event.target.value)}
                placeholder="Example: person, car, bus"
                style={fieldStyle}
              />
              <small style={{ color: "#8295ad" }}>
                Separate class names with commas. Leave empty to detect all classes.
              </small>
            </label>
          )}

          <button
            type="submit"
            disabled={loading || !file}
            style={{
              ...primaryButton,
              marginTop: "24px",
              opacity: loading || !file ? 0.55 : 1,
              cursor: loading || !file ? "not-allowed" : "pointer"
            }}
          >
            {loading ? (
              <>
                <RefreshCw size={17} />
                {isImage ? "Detecting Objects..." : "Processing Video..."}
              </>
            ) : (
              <>
                <Play size={17} />
                {isImage ? "Run Image Detection" : "Start Video Tracking"}
              </>
            )}
          </button>

          {loading && (
            <p style={{ color: "#18c9dc", marginTop: "15px" }}>
              AI processing is running. Please keep this page open.
              {isImage
                ? " Image detection usually finishes quickly."
                : " Video processing may take several minutes depending on video length and CPU speed."}
            </p>
          )}
        </div>
      </form>

      {error && (
        <div style={{
          ...panelStyle,
          borderColor: "#a94350",
          color: "#ff9da7"
        }}>
          <AlertCircle size={18} style={{ verticalAlign: "middle", marginRight: 8 }} />
          {error}
        </div>
      )}

      {result && (
        <div style={panelStyle}>
          <h2 style={{ color: "#55dfad", marginTop: 0 }}>
            <CheckCircle2 size={22} style={{ verticalAlign: "middle", marginRight: 8 }} />
            Analysis Completed
          </h2>

          <div style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fit, minmax(145px, 1fr))",
            gap: "12px",
            margin: "20px 0"
          }}>
            <ResultStat label="Analysis ID" value={analysisId ?? "—"} />
            <ResultStat label="Objects Detected" value={result.total_objects ?? 0} />
            <ResultStat
              label={isImage ? "Processing Time" : "Unique Tracks"}
              value={
                isImage
                  ? `${Number(result.processing_time || 0).toFixed(2)} s`
                  : result.unique_tracks ?? 0
              }
            />
            {!isImage && (
              <ResultStat
                label="Frames Processed"
                value={`${result.processed_frames ?? 0} / ${result.total_frames ?? 0}`}
              />
            )}
          </div>

          {!isImage && (
            <div style={{ color: "#aebbd0", marginBottom: "18px" }}>
              Duration: {result.duration ?? "—"} seconds ·
              FPS: {result.fps ?? "—"} ·
              Processing: {Number(result.processing_time || 0).toFixed(2)} seconds
            </div>
          )}

          {Object.keys(resultClasses).length > 0 && (
            <div style={{ marginBottom: "20px" }}>
              <h3>Detected Classes</h3>
              {Object.entries(resultClasses).map(([name, count]) => (
                <div
                  key={name}
                  style={{
                    display: "flex",
                    justifyContent: "space-between",
                    padding: "10px 0",
                    borderBottom: "1px solid #263951"
                  }}
                >
                  <span>{name}</span>
                  <strong>{count}</strong>
                </div>
              ))}
            </div>
          )}

          {annotatedUrl && (
            <div style={{ marginTop: "24px" }}>
              <h3>Annotated {isImage ? "Image" : "Video"}</h3>

              {isImage ? (
                <img
                  src={annotatedUrl}
                  alt="YOLO annotated detection result"
                  style={{
                    display: "block",
                    maxWidth: "100%",
                    maxHeight: "550px",
                    objectFit: "contain",
                    borderRadius: "10px",
                    background: "#07111f"
                  }}
                />
              ) : (
                <video
                  key={annotatedUrl}
                  src={annotatedUrl}
                  controls
                  playsInline
                  style={{
                    display: "block",
                    width: "100%",
                    maxHeight: "550px",
                    background: "#000",
                    borderRadius: "10px"
                  }}
                />
              )}

              <a
                href={annotatedUrl}
                target="_blank"
                rel="noreferrer"
                style={{
                  display: "inline-block",
                  marginTop: "15px",
                  color: "#18c9dc"
                }}
              >
                Open annotated {isImage ? "image" : "video"}
              </a>
            </div>
          )}
        </div>
      )}
    </section>
  );
}

function ResultStat({ label, value }) {
  return (
    <div style={{
      background: "#0a1929",
      border: "1px solid #263951",
      borderRadius: "10px",
      padding: "15px"
    }}>
      <div style={{ color: "#91a3ba", fontSize: "12px" }}>{label}</div>
      <div style={{ fontSize: "24px", fontWeight: 700, marginTop: "7px" }}>
        {value}
      </div>
    </div>
  );
}

function Dashboard({ analytics, loading, error, loadAnalytics }) {
  const classData = Object.entries(
    analytics?.most_detected_classes || {}
  ).map(([name, count]) => ({ name, count }));

  const stats = [
    {
      title: "Images Analyzed",
      value: analytics?.total_images_analyzed ?? "—",
      icon: Camera,
      color: "cyan"
    },
    {
      title: "Videos Analyzed",
      value: analytics?.total_videos_analyzed ?? "—",
      icon: Video,
      color: "purple"
    },
    {
      title: "Objects Detected",
      value: analytics?.total_objects_detected?.toLocaleString("en-IN") ?? "—",
      icon: ScanEye,
      color: "blue"
    },
    {
      title: "Unique Tracks",
      value: analytics?.total_unique_tracks?.toLocaleString("en-IN") ?? "—",
      icon: Activity,
      color: "green"
    }
  ];

  const totalClassDetections = classData.reduce(
    (sum, item) => sum + item.count,
    0
  );

  return (
    <section className="dashboard-content">
      <div className="welcome-row">
        <div>
          <div className="eyebrow">
            <Zap size={14} />
            COMPUTER VISION PLATFORM
          </div>
          <h1>Intelligence Dashboard</h1>
          <p>
            Monitor visual intelligence, object detection and tracking performance.
          </p>
        </div>

        <button
          className="refresh-button"
          onClick={loadAnalytics}
          disabled={loading}
        >
          <RefreshCw size={16} className={loading ? "spin" : ""} />
          Refresh Data
        </button>
      </div>

      {error && (
        <div className="error-banner">
          <ShieldCheck size={18} />
          <span>
            Backend connection failed: {error}. Make sure FastAPI is running on port 8000.
          </span>
        </div>
      )}

      <div className="section-heading">
        <div>
          <h3>Platform Overview</h3>
          <p>Your computer vision performance at a glance</p>
        </div>
        <span className="updated-label">
          <span className="live-dot"></span>
          {loading ? "Loading data..." : error ? "Connection error" : "Analytics loaded"}
        </span>
      </div>

      <div className="stats-grid">
        {stats.map((item) => {
          const Icon = item.icon;
          return (
            <div className="stat-card" key={item.title}>
              <div className="stat-top">
                <span>{item.title}</span>
                <div className={`stat-icon ${item.color}`}>
                  <Icon size={20} />
                </div>
              </div>
              <div className="stat-value">
                {loading ? "..." : item.value}
              </div>
              <div className="stat-footer">
                <span className="stat-indicator">LIVE DATA</span>
                <span>From PostgreSQL</span>
              </div>
            </div>
          );
        })}
      </div>

      <div className="analytics-grid">
        <div className="panel chart-panel">
          <div className="panel-header">
            <div>
              <h3>Object Detection Analytics</h3>
              <p>Most frequently detected object classes</p>
            </div>
            <div className="panel-icon"><Activity size={18} /></div>
          </div>

          {classData.length > 0 ? (
            <div className="chart-area">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={classData}
                  margin={{ top: 15, right: 12, left: 0, bottom: 5 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="#243044" vertical={false} />
                  <XAxis
                    dataKey="name"
                    stroke="#8290a6"
                    tick={{ fill: "#a7b3c5", fontSize: 11 }}
                    axisLine={false}
                    tickLine={false}
                  />
                  <YAxis
                    stroke="#8290a6"
                    tick={{ fill: "#a7b3c5", fontSize: 11 }}
                    axisLine={false}
                    tickLine={false}
                  />
                  <Tooltip
                    contentStyle={{
                      background: "#101a2b",
                      border: "1px solid #263951",
                      borderRadius: 10,
                      color: "#ffffff"
                    }}
                  />
                  <Bar dataKey="count" name="Detections" fill="#18c9dc" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <div className="empty-state">
              {loading ? "Loading chart..." : "No detection data available"}
            </div>
          )}
        </div>

        <div className="panel class-panel">
          <div className="panel-header">
            <div>
              <h3>Detection Breakdown</h3>
              <p>Detected object distribution</p>
            </div>
            <ScanEye size={19} color="#18c9dc" />
          </div>

          <div className="class-list">
            {classData.length > 0 ? classData.map((item, index) => {
              const percentage = totalClassDetections > 0
                ? (item.count / totalClassDetections) * 100
                : 0;

              return (
                <div className="class-row" key={item.name}>
                  <div className="class-info">
                    <span className="class-number">
                      {String(index + 1).padStart(2, "0")}
                    </span>
                    <span className="class-name">{item.name}</span>
                    <strong>{item.count.toLocaleString("en-IN")}</strong>
                  </div>
                  <div className="progress-track">
                    <div className="progress-fill" style={{ width: `${percentage}%` }} />
                  </div>
                </div>
              );
            }) : (
              <div className="empty-state">
                {loading ? "Loading..." : "No classes found"}
              </div>
            )}
          </div>
        </div>
      </div>

      <div className="bottom-grid">
        <div className="panel performance-panel">
          <div className="panel-header">
            <div>
              <h3>Processing Performance</h3>
              <p>Average processing time per analysis</p>
            </div>
            <Zap size={19} color="#b58cff" />
          </div>
          <div className="performance-value">
            {loading ? "..." : `${analytics?.average_processing_time ?? 0} s`}
          </div>
          <div className="performance-caption">Average processing time</div>
        </div>

        <div className="panel engine-panel">
          <div className="panel-header">
            <div>
              <h3>AI Engine Status</h3>
              <p>Core platform services</p>
            </div>
            <Database size={19} color="#18c9dc" />
          </div>

          {[
            "YOLO11n Detection Engine",
            "ByteTrack Tracking Engine",
            "PostgreSQL Database",
            "FastAPI Backend"
          ].map((service) => (
            <div className="service-row" key={service}>
              <span>{service}</span>
              <span className="service-status">
                <span className="live-dot"></span>
                Ready
              </span>
            </div>
          ))}
        </div>
      </div>

      <footer className="footer">
        <span>© 2026 VISIONFORGE AI</span>
        <span>Computer Vision Intelligence Studio</span>
      </footer>
    </section>
  );
}

function App() {
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [page, setPage] = useState("dashboard");

  async function loadAnalytics() {
    setLoading(true);
    setError("");

    try {
      const response = await fetch(`${API}/api/v1/analytics/dashboard`);

      if (!response.ok) {
        throw new Error(`Backend returned HTTP ${response.status}`);
      }

      const data = await response.json();
      setAnalytics(data);
    } catch (err) {
      setError(err.message || "Unable to connect to backend");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadAnalytics();
  }, []);

  const navigation = [
    { id: "dashboard", label: "Dashboard", icon: LayoutDashboard },
    { id: "image", label: "Image Intelligence", icon: Camera },
    { id: "video", label: "Video Intelligence", icon: Video },
    { id: "analytics", label: "Advanced Analytics", icon: BarChart }
  ];

  const pageTitle = {
    dashboard: "Dashboard",
    image: "Image Intelligence",
    video: "Video Intelligence",
    analytics: "Advanced Analytics"
  };

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon"><BrainCircuit size={27} /></div>
          <div>
            <h2>VISIONFORGE</h2>
            <span>AI INTELLIGENCE STUDIO</span>
          </div>
        </div>

        <div className="nav-label">WORKSPACE</div>

        <nav className="navigation">
          {navigation.map((item) => {
            const Icon = item.icon;
            return (
              <button
                key={item.id}
                type="button"
                className={`nav-item ${page === item.id ? "active" : ""}`}
                onClick={() => setPage(item.id)}
                style={{
                  width: "100%",
                  border: 0,
                  background: page === item.id ? undefined : "transparent",
                  color: "inherit",
                  textAlign: "left",
                  cursor: "pointer",
                  font: "inherit"
                }}
              >
                <Icon size={19} />
                {item.label}
              </button>
            );
          })}
        </nav>

        <div className="sidebar-bottom">
          <div className="system-card">
            <div className="system-heading">
              <span className="live-dot"></span>
              SYSTEM STATUS
            </div>
            <p>AI Engine Operational</p>
            <small>YOLO11n · PostgreSQL</small>
          </div>

          <button
            className="nav-item"
            type="button"
            onClick={() => setPage("dashboard")}
            style={{
              width: "100%",
              border: 0,
              background: "transparent",
              color: "inherit",
              textAlign: "left",
              cursor: "pointer",
              font: "inherit"
            }}
          >
            <Settings size={19} />
            Settings
          </button>

          <div className="version">VISIONFORGE AI · v1.0.0</div>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div className="mobile-brand">
            <BrainCircuit size={23} />
            VISIONFORGE AI
          </div>

          <div className="breadcrumb">
            Workspace <span>/</span> {pageTitle[page]}
          </div>

          <div className="topbar-right">
            <div className="connection">
              <span className="live-dot"></span>
              Backend connection
            </div>
            <div className="profile">VF</div>
          </div>
        </header>

        {page === "image" || page === "video" ? (
          <UploadWorkspace
            type={page}
            onBack={() => setPage("dashboard")}
            onCompleted={loadAnalytics}
          />
        ) : (
          <Dashboard
            analytics={analytics}
            loading={loading}
            error={error}
            loadAnalytics={loadAnalytics}
          />
        )}
      </main>
    </div>
  );
}

export default App;
