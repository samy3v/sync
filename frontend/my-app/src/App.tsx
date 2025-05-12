import React from 'react';
import './App.css';

import { Routes, Route } from "react-router-dom";
import LoginPage from "./pages/Login";
import HomePage from "./pages/Home";
import SignUp from "./pages/SignUp";
import Recommendation from './pages/Recommendation';
import Saved from './pages/Saved';
import MapPage from "./pages/map";
import UploadTakeout from "./pages/UploadTakeout";

import "./App.css";


function App() {
  return (
    <Routes>
      <Route path="/" element={<HomePage />} />
      <Route path="/login" element={<LoginPage />} />
      <Route path="/signup" element={<SignUp />} />
      <Route path="/recommendations" element={<Recommendation />}/>
      <Route path="/saved" element={<Saved />}/>
      <Route path="/map" element={<MapPage/>}/>
      <Route path="/upload-takeout" element={<UploadTakeout />} />
    </Routes>
  );
}

export default App;
