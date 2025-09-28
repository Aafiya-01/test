# 📊 Streamlit Data Processing Dashboard

This Streamlit app integrates with your existing Node.js backend to provide a web interface for file uploads and data processing visualization.

## 🚀 Features

- **Multi-format file upload**: CSV, Excel, JSON, XML
- **Real-time metrics**: Success rates, error counts, processing statistics
- **MongoDB Atlas integration**: Uses your existing backend API
- **File management**: View uploaded files and their processing status
- **Data quality visualization**: Charts and metrics for data validation

## 📋 Prerequisites

1. **Node.js Backend Running**: Your `mongo-backend` server must be running on `http://localhost:3000`
2. **Python 3.8+**: Required for Streamlit
3. **Dependencies**: Install required packages

## 🛠️ Installation & Setup

### 1. Install Dependencies
```bash
cd streamlit-app
pip install -r requirements.txt
```

### 2. Start Your Node.js Backend
```bash
# In another terminal, from your project root
cd mongo-backend
node index.js
```

### 3. Run Streamlit App
```bash
# From streamlit-app directory
streamlit run app.py
```

The app will open at `http://localhost:8501`

## 🔗 API Integration

The Streamlit app connects to your existing backend endpoints:

- `GET /dashboard/metrics` - Get processing metrics
- `GET /files` - Get uploaded files list  
- `POST /upload` - Upload new files
- `GET /files/:id/details` - Get file details

## 📊 Dashboard Features

### File Upload
- Upload multiple files simultaneously
- Preview files before upload
- Real-time upload progress
- Processing status tracking

### Metrics Display
- **Processed Files**: Total number of uploaded files
- **Total Rows**: Total records processed
- **Successful Rows**: Records without errors
- **Error Rows**: Records with validation errors
- **Success Rate**: Percentage of successful records
- **Error Rate**: Percentage of records with errors

### Data Quality Visualization
- Bar chart showing successful vs error rows
- File processing status table
- Real-time metrics updates

## 🎯 How It Works

1. **File Upload**: User uploads files through Streamlit interface
2. **Backend Processing**: Files are sent to your Node.js backend
3. **MongoDB Storage**: Backend processes files and stores in MongoDB Atlas
4. **Data Validation**: Backend validates each row and tracks errors
5. **Metrics Display**: Streamlit fetches and displays real-time metrics

## 🔧 Configuration

### Backend URL
Update the `BACKEND_URL` in `app.py` if your backend runs on a different port:
```python
BACKEND_URL = "http://localhost:3000"  # Change if needed
```

### MongoDB Connection
The app uses your existing MongoDB Atlas connection through the backend - no additional configuration needed.

## 📈 Data Flow

```
Streamlit App → Node.js Backend → MongoDB Atlas
     ↓              ↓                    ↓
File Upload → Processing & Validation → Storage
     ↓              ↓                    ↓
Metrics ← API Response ← Database Query
```

## 🚨 Troubleshooting

### Backend Connection Issues
- Ensure your Node.js backend is running on port 3000
- Check the backend status in the Streamlit sidebar
- Verify MongoDB Atlas connection in your backend

### File Upload Issues
- Check file format support (CSV, Excel, JSON, XML)
- Ensure file size is within limits (50MB default)
- Verify backend upload endpoint is working

### Metrics Not Updating
- Click "Refresh Metrics" button
- Check backend `/dashboard/metrics` endpoint
- Verify MongoDB collections have data

## 🎨 Customization

### Styling
- Modify `.streamlit/config.toml` for theme changes
- Update colors and layout in `app.py`

### Additional Features
- Add more file format support
- Implement file download functionality
- Add data export features
- Create custom validation rules

## 📝 Notes

- The app is designed to work with your existing two-collection architecture (`auditings` and `customertransactions`)
- All file processing and validation logic remains in your Node.js backend
- Streamlit provides the user interface and visualization layer
- Real-time updates require manual refresh (can be enhanced with WebSocket integration)
