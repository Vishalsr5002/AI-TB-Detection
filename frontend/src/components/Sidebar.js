import React from "react";

function Sidebar({setPage,setLoggedIn}){

  return(

    <div className="sidebar">

      <h2>TB System</h2>

      <button onClick={()=>setPage("dashboard")}>
        Dashboard
      </button>

      <button onClick={()=>setPage("history")}>
        Patient History
      </button>

      <button onClick={()=>setLoggedIn(false)}>
        Logout
      </button>

    </div>

  );

}

export default Sidebar;
