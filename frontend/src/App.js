import React, { useState } from "react";
import Login from "./components/Login";
import Sidebar from "./components/Sidebar";
import Header from "./components/Header";
import Dashboard from "./components/Dashboard";
import PatientHistory from "./components/PatientHistory";
import "./App.css";

function App(){

  const [loggedIn,setLoggedIn] = useState(false);
  const [page,setPage] = useState("dashboard");

  if(!loggedIn){
    return <Login setLoggedIn={setLoggedIn}/>
  }

  return(

    <div className="layout">

      <Sidebar setPage={setPage} setLoggedIn={setLoggedIn}/>

      <div className="main">

        <Header/>

        {page === "dashboard" && <Dashboard/>}

        {page === "history" && <PatientHistory/>}

      </div>

    </div>

  );
}

export default App;
